//! Logical terminal sessions: a transport is not a process controller.
use super::*;

impl Kernel {
    /// Trusted terminal binding. Controller is a live service incarnation with
    /// three scoped post capabilities targeting the application's endpoints.
    pub fn native_bind_session(&mut self,application:ProcessKey,controller:ProcessKey,
        geometry:u64,attention:u64,close:u64)->Result<u64,Error> {
        if !self.native_live(application)||!self.native_live(controller){return Err(Error::Denied);}
        self.native_charge(controller)?;
        let r=self.native_events.as_mut().unwrap();
        let (g,ge)=r.event_grant(controller,geometry,POST)?;
        let (a,ae)=r.event_grant(controller,attention,POST)?;
        let (c,ce)=r.event_grant(controller,close,POST)?;
        if ge.owner!=application||ae.owner!=application||ce.owner!=application
            || g==a||g==c||a==c
            || !matches!(ge.item,Item::Endpoint{kind:ChannelKind::Latest,session:None,..})
            || !matches!(ae.item,Item::Endpoint{kind:ChannelKind::Ordered,session:None,..})
            || !matches!(ce.item,Item::Endpoint{kind:ChannelKind::Ordered,session:None,..}) {
            return Err(Error::Denied);
        }
        let session=r.insert(application,Item::Session{controller,attachment:1,phase:SessionPhase::Attached,
            geometry,attention,close})?;
        // All endpoints were validated above. Bind them exactly once in
        // this cut; ordinary posts cannot masquerade as transport events.
        for endpoint in [g,a,c] {
            if let Item::Endpoint{session:binding,..}=&mut r.get_mut(endpoint)?.item {
                *binding=Some(session);
            }
        }
        Ok(session)
    }
    fn native_session_entry(&self,controller:ProcessKey,session:u64)->Result<Entry,Error> {
        if !self.native_live(controller){return Err(Error::Denied);}
        let e=self.native_events.as_ref().ok_or(Error::Denied)?.get(session)?;
        match e.item {
            Item::Session{controller:c,..} if c==controller=>Ok(e),
            _=>Err(Error::Denied),
        }
    }
    pub fn native_session_detach(&mut self,controller:ProcessKey,session:u64,epoch:u64)->Result<(),Error> {
        let e=self.native_session_entry(controller,session)?;
        let Item::Session{attachment,phase,geometry,attention,close,..}=e.item else{unreachable!()};
        if attachment!=epoch||phase!=SessionPhase::Attached{return Err(Error::Stale);}
        self.native_events.as_mut().unwrap().get_mut(session)?.item=Item::Session{
            controller,attachment,phase:SessionPhase::Detached,geometry,attention,close};
        Ok(())
    }
    pub fn native_session_reattach(&mut self,controller:ProcessKey,session:u64)->Result<u64,Error> {
        self.native_charge(controller)?;
        let e=self.native_session_entry(controller,session)?;
        let Item::Session{attachment,phase,geometry,attention,close,..}=e.item else{unreachable!()};
        if phase!=SessionPhase::Detached||!self.native_live(e.owner){return Err(Error::Closed);}
        let attachment=attachment.checked_add(1).ok_or(Error::Exhausted)?;
        self.native_events.as_mut().unwrap().get_mut(session)?.item=Item::Session{
            controller,attachment,phase:SessionPhase::Attached,geometry,attention,close};
        Ok(attachment)
    }
    pub fn native_terminal_post(&mut self,controller:ProcessKey,session:u64,epoch:u64,kind:TerminalKind,value:u64)->Result<u64,Error> {
        self.native_charge(controller)?;
        let e=self.native_session_entry(controller,session)?;
        let Item::Session{attachment,phase,geometry,attention,..}=e.item else{unreachable!()};
        if phase!=SessionPhase::Attached||attachment!=epoch||!self.native_live(e.owner){return Err(Error::Stale);}
        let grant=match kind {TerminalKind::Geometry=>geometry,TerminalKind::Attention=>attention,
            TerminalKind::CloseNotice=>return Err(Error::Denied)};
        self.native_post_bound(controller,grant,value,Some(session))
    }
    /// Close cut is single use. Return whether the optional notice was
    /// admitted. A full/missing notice channel or exhausted ordinary work
    /// cannot undo explicit session closure, and cannot terminate the app.
    pub fn native_session_close(&mut self,controller:ProcessKey,session:u64,epoch:u64)->Result<bool,Error> {
        let e=self.native_session_entry(controller,session)?;
        let Item::Session{attachment,phase,geometry,attention,close,..}=e.item else{unreachable!()};
        if phase==SessionPhase::Closed||attachment!=epoch{return Err(Error::Stale);}
        self.native_events.as_mut().unwrap().get_mut(session)?.item=Item::Session{
            controller,attachment,phase:SessionPhase::Closed,geometry,attention,close};
        // Only this exact transition can post the designated close notice.
        Ok(self.native_charge(controller).and_then(|_|self.native_post_bound(controller,close,0,Some(session))).is_ok())
    }
    pub fn native_session_collect(&mut self,controller:ProcessKey,session:u64)->Result<(),Error> {
        let e=self.native_session_entry(controller,session)?;
        if !matches!(e.item,Item::Session{phase:SessionPhase::Closed,..}){return Err(Error::Busy);}
        self.native_events.as_mut().unwrap().remove(session);Ok(())
    }
}
