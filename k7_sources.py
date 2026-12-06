# SPDX-License-Identifier: GPL-3.0-or-later
"""Single-worker source arbitration. All times are monotonic seconds."""
from k7_virtual import StudioReader

class SDKReader:
    def __init__(self,source,open_map,decode):
        self.source=source; self.open_map=open_map; self.decode=decode
        self.mapping=None; self.raw=None; self.frame=None; self.last_change=None; self.opened=0.; self.retry=0.; self.error=''
    def close(self):
        if self.mapping is not None: self.mapping.close()
        self.mapping=None; self.raw=None; self.frame=None; self.last_change=None; self.retry=0.
    def read(self,now):
        if now<self.retry: return False,None,self.error
        try:
            if self.mapping is None:
                self.mapping=self.open_map(self.source); self.opened=now
            raw=self.mapping.snapshot()
            if raw is not None and raw!=self.raw:
                f=self.decode(raw,self.source)
                if f is not None:
                    if self.frame is not None and f[:3]!=self.frame[:3] and f[3] is not None: self.last_change=now
                    self.frame=f; self.raw=raw
            if now-max(self.opened,self.last_change if self.last_change is not None else self.opened)>3:
                # Refresh a stale view without losing the last observed frame identity.
                # A reader handle can otherwise keep an abandoned mapping alive.
                self.mapping.close(); self.mapping=None; self.opened=now
            self.error=''
            live=self.frame is not None and self.frame[3] is not None and self.last_change is not None and now-self.last_change<1.5
            return live,self.frame[3] if live else None,''
        except (OSError,ValueError) as e:
            self.close(); self.retry=now+1.5; self.error=str(e)
            return False,None,self.error

class SourceManager:
    """SDK has priority; Studio is fallback. Probe SDK only during fallback or search."""
    def __init__(self,open_map,decode,studio_factory=StudioReader):
        self.open_map=open_map; self.decode=decode; self.studio_factory=studio_factory
        self.key=None; self.readers={}; self.active=None; self.last_active=None; self.cached=None
        self.due=0.; self.probe_at=0.; self.loss=None; self.unchanged_since=0.; self.last_error=''
    def close(self):
        for reader in self.readers.values(): reader.close()
        self.readers={}; self.key=None; self.active=None; self.cached=None; self.due=0.; self.loss=None
    def _reader(self,name):
        if name not in self.readers:
            self.readers[name]=self.studio_factory() if name=='Studio' else SDKReader(name,self.open_map,self.decode)
        return self.readers[name]
    def _take(self,name,cells,now,period,watchdog):
        changed=self.cached is None or self.cached[0]!=name or self.cached[2]!=cells
        if changed: self.unchanged_since=now
        if self.active!=name:
            self.active=name; self.last_active=name; self.probe_at=now+watchdog if watchdog else float('inf')
        self.loss=None; self.cached=(name,True,list(cells),'')
        self.due=now+period
        return self.cached
    def read(self,now,selected,auto,period,search,loss_delay,watchdog,static_after,static_interval,studio_static_interval=.1):
        # 0 in an older config meant off; migrate to a low-rate priority probe.
        watchdog=max(.25,watchdog or .5) if auto and selected!='Studio' else 0.
        key=(selected,bool(auto),period,search,loss_delay,watchdog,static_after,static_interval,studio_static_interval)
        if self.key!=key:
            self.close(); self.key=key; self.probe_at=now+watchdog if watchdog else float('inf')
        allowed=[selected]+(['Studio'] if auto and selected!='Studio' else [])
        if self.active is not None:
            # SDK priority: Studio may retain its last frame indefinitely.
            if self.active=='Studio' and len(allowed)>1 and watchdog and now>=self.probe_at:
                self.probe_at=now+watchdog
                live,cells,err=self._reader(selected).read(now)
                if live: return self._take(selected,cells,now,period,watchdog)
            if now<self.due: return self.cached
            live,cells,err=self._reader(self.active).read(now)
            if live:
                result=self._take(self.active,cells,now,period,watchdog)
                # Identical RGB is not a lost source. Reduce sampling after a quiet period.
                if now-self.unchanged_since>=static_after:
                    self.due=now+max(period,studio_static_interval if self.active=='Studio' else static_interval)
                return result
            if self.loss is None: self.loss=now
            if now-self.loss<loss_delay:
                self.due=now+period; return self.cached
            old=self.active; self.active=None; self.cached=None; self.due=now
            self._reader(old).close()
            # Reacquire in priority order, then use Studio as fallback.
            allowed=[selected]+(['Studio'] if auto and selected!='Studio' else [])
        if now<self.due and self.cached is not None: return self.cached
        errors=[]
        for name in allowed:
            live,cells,err=self._reader(name).read(now)
            if live: return self._take(name,cells,now,period,watchdog)
            if err: errors.append(name+': '+err)
        self.due=now+search; self.cached=(selected,False,None,'; '.join(errors)); return self.cached
