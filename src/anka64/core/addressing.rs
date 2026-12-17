//! Checked CPU-to-fabric translation, shared by every memory width.
use super::*;

impl AddressMap {
    /// Resolve a nonempty half-open range in one unambiguous mapping.
    /// Virtual and object exclusive ends must be representable in u64, as in
    /// MemoryRequest admission. Even a partial overlapping entry is ambiguous;
    /// adjacent entries cannot be stitched together, including same-object ones.
    pub fn resolve_range_single_entry(&self, address: u64, length: u64) -> Option<(ObjectId, u64)> {
        if length == 0 { return None; }
        let end = address.checked_add(length)?;
        let mut selected = None;
        for entry in &self.entries {
            if entry.size == 0 || entry.virt_base >= end { continue; }
            let entry_end = entry.virt_base.checked_add(entry.size);
            if entry_end.is_some_and(|limit| limit <= address) { continue; }
            // An overflowing mapping intersects this request's mathematical
            // range. It cannot manufacture a wrapped low-address mapping.
            let entry_end = entry_end?;
            if selected.is_some() || address < entry.virt_base || end > entry_end {
                return None;
            }
            let offset = entry.obj_offset.checked_add(address - entry.virt_base)?;
            offset.checked_add(length)?;
            selected = Some((entry.object, offset));
        }
        selected
    }
}

impl Anka64Core {
    /// The signed displacement is checked before narrowing to a request.
    /// Translation failure creates no operand transaction and changes no core
    /// state. Fabric still owns authority, lifetime and commit checks.
    pub(super) fn scalar_request(&self, base: u64, displacement: i64, width: Width,
                                 kind: AccessKind) -> Result<MemoryRequest, FaultRecord> {
        let address = base.checked_add_signed(displacement);
        let resolved = address.and_then(|a| self.address_map.resolve_range_single_entry(a, width.bytes()));
        let (object, offset) = resolved.ok_or_else(|| FaultRecord {
            agent: self.agent, domain: self.domain, privilege: self.privilege,
            transaction: TransactionId(0), object: ObjectId(0), generation: None,
            offset: address.unwrap_or(base), width, length: width.bytes(),
            kind, pc: Some(self.pc), reason: FaultReason::TranslationFault,
        })?;
        Ok(self.make_request(object, offset, width, kind))
    }
}
