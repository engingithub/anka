//! TC208. The working directory belongs to a single admitted Service.
//! Retain a normal path slot and its DR132 pins, never an ambient host path.
use super::*;

impl Service {
    // Revalidate every edge under the current actor at one settled revision.
    // Construct only the part below the supplied root. A spelling is never
    // used to recover a capability or to select a replacement object.
    fn cwd_spelling(&mut self, path: &ResolvedPath) -> Result<usize, Error> {
        if self.uncertain.is_some() || self.file_uncertain.is_some() {
            return Err(Error::CommitUncertain);
        }
        let first = path.chain.first().ok_or(Error::Authority)?;
        if first.id() != self.cap(self.slot(self.root)?)?.id() {
            return Err(Error::Authority);
        }
        self.adapter_spend()?;
        self.binding.store.check_scope(first, self.actor, &mut self.binding.evidence)?;
        self.binding.store.check_directory(first, self.actor, dr::LOOKUP, &mut self.binding.evidence)?;
        let limit = self.binding.adapters.path_bytes.min(self.buffer.len());
        let mut end = 0usize;
        for pair in path.chain.windows(2) {
            self.adapter_spend()?;
            let name = self.binding.store.cwd_edge(&pair[0], &pair[1], self.actor,
                                                    &mut self.binding.evidence)?;
            let next = end.checked_add(1 + name.bytes().len()).ok_or(Error::Capacity)?;
            if next >= limit { return Err(Error::Capacity); }
            self.buffer[end] = b'/';
            self.buffer[end+1..next].copy_from_slice(name.bytes());
            end = next;
        }
        if end == 0 {
            if limit < 2 { return Err(Error::Capacity); }
            self.buffer[0] = b'/';
            end = 1;
        }
        self.buffer[end] = 0;
        Ok(end+1)
    }

    pub(super) fn refresh_cwd(&mut self, i: usize) -> Result<usize, Error> {
        let revision = self.binding.store.revision()?;
        let mut path = self.slots[i].path.take().ok_or(Error::Authority)?;
        let result = self.cwd_spelling(&path).and_then(|size| {
            if self.binding.store.revision()? != revision { return Err(Error::Conflict); }
            path.revision = revision;
            Ok(size)
        });
        self.slots[i].path = Some(path);
        result
    }
}

impl Kernel {
    pub(super) fn install_cwd(&mut self, s: &mut Service, path: ResolvedPath) -> Result<(), Error> {
        s.cwd_spelling(&path)?;
        if s.binding.store.revision()? != path.revision { return Err(Error::Conflict); }
        let old = if s.cwd == s.root { None } else { Some(s.slot(s.cwd)?) };
        if old.is_some() && self.fabric.scoped_pointers.opaque_owner(s.cwd) != Some(s.owner) {
            return Err(Error::Authority);
        }
        // All fallible admission precedes publication. Reuse the old slot,
        // but never redirect a pointer that the application might still hold.
        let next = if path.chain.len() == 1 {
            None
        } else {
            if old.is_none() && (s.slots.len() >= s.binding.store.profile().capabilities ||
                s.slots.iter().filter(|x| x.path.is_some()).count() >= s.binding.adapters.paths) {
                return Err(Error::Capacity);
            }
            let cap = path.chain.last().ok_or(Error::Authority)?.clone();
            let ptr = self.fabric.scoped_pointers.issue_opaque(s.owner).map_err(|_| Error::Capacity)?;
            let mut slot = Slot::new(ptr, Resource::Scope(cap));
            slot.path = Some(path);
            Some(slot)
        };
        if let Some(i) = old {
            if self.fabric.scoped_pointers.retire_opaque(s.cwd, s.owner).is_err() {
                if let Some(slot) = next {
                    let _ = self.fabric.scoped_pointers.retire_opaque(slot.pointer, s.owner);
                }
                return Err(Error::Authority);
            }
            s.slots.remove(i);
        }
        s.cwd = s.root;
        if let Some(slot) = next {
            s.cwd = slot.pointer;
            s.slots.push(slot);
        }
        s.staged = None;
        s.staged_path = None;
        s.target = None;
        s.expected = None;
        Ok(())
    }
}
