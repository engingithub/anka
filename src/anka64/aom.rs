//! Anka Object Module (AOM) v6 compact parser and structural validator.
//!
//! Phase 10.3 freezes the first byte-level object format.  AOM is deliberately
//! small: one code section, an optional read-only-data section, a counted
//! function symbol table, and fixed-width typed relocations.  It is an object
//! representation only; parsing a valid module grants no execution authority.

pub const AOM_MAGIC: [u8; 8] = *b"ANKAOM1\0";
pub const AOM_VERSION: u64 = 6;
pub const AOM_SYMBOL_DATA: u64 = 2;
pub const AOM_BINDING_INTERNAL: u64 = 3;
pub const AOM_SECTION_STATIC: u64 = 3;
pub const AOM_HEADER_SIZE: u64 = 112;
pub const AOM_SYMBOL_SIZE: u64 = 192;
pub const AOM_INLINE_PARAMETERS: usize = 8;
pub const AOM_RELOCATION_SIZE: u64 = 48;
pub const AOM_SECTION_UNDEFINED: u64 = 0;
pub const AOM_SECTION_CODE: u64 = 1;
pub const AOM_SECTION_RODATA: u64 = 2;
pub const AOM_BINDING_EXPORT: u64 = 1;
pub const AOM_BINDING_IMPORT: u64 = 2;
pub const AOM_SYMBOL_FUNCTION: u64 = 1;
/// Signature-only external function. Uses the existing undefined/import
/// record and ATY1 function signature, with no entry or relocation authority.
pub const AOM_SYMBOL_FUNCTION_DECLARATION: u64 = 3;
pub const AOM_RELOC_CALL_PC22: u64 = 1;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AomHeader {
    pub total_size: u64,
    pub code_offset: u64,
    pub code_size: u64,
    pub code_align: u64,
    pub rodata_offset: u64,
    pub rodata_size: u64,
    pub rodata_align: u64,
    pub symbol_offset: u64,
    pub symbol_count: u64,
    pub relocation_offset: u64,
    pub relocation_count: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AomSymbol {
    pub name: String,
    pub binding: u64,
    pub kind: u64,
    pub section: u64,
    pub value: u64,
    pub size: u64,
    pub return_type: u64,
    pub parameter_types: Vec<u64>,
}

impl AomSymbol {
    pub fn is_export(&self) -> bool {
        self.binding == AOM_BINDING_EXPORT
    }

    pub fn is_import(&self) -> bool {
        self.binding == AOM_BINDING_IMPORT && !self.is_function_declaration()
    }

    pub fn is_function_declaration(&self) -> bool {
        self.kind == AOM_SYMBOL_FUNCTION_DECLARATION
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AomRelocation {
    pub section: u64,
    pub offset: u64,
    pub width: u64,
    pub kind: u64,
    pub symbol_index: u64,
    pub addend: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AomModule {
    /// Exact ATY1 trailer when present. No execution authority.
    pub interface: Vec<u8>,
    pub header: AomHeader,
    pub code: Vec<u8>,
    pub rodata: Vec<u8>,
    pub symbols: Vec<AomSymbol>,
    pub relocations: Vec<AomRelocation>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum AomError {
    Truncated,
    BadMagic,
    UnsupportedVersion(u64),
    BadHeaderSize(u64),
    BadTotalSize,
    BadAlignment,
    BadSectionBounds,
    BadTableGeometry,
    BadSymbol,
    DuplicateSymbol,
    BadRelocation,
    BadInterface,
}

fn read_u64(bytes: &[u8], offset: usize) -> Result<u64, AomError> {
    let end = offset.checked_add(8).ok_or(AomError::Truncated)?;
    let word = bytes.get(offset..end).ok_or(AomError::Truncated)?;
    Ok(u64::from_le_bytes(word.try_into().expect("eight-byte AOM word")))
}

fn aligned(value: u64, alignment: u64) -> bool {
    alignment != 0 && alignment.is_power_of_two() && value % alignment == 0
}

/// FP01 v1 logical scalar tags. The tag for binary128 occupies one
/// signature position and two ordinary registers, even at odd indices.
pub fn soft_float_registers(result: u64, args: &[u64]) -> Option<Vec<u8>> {
    if args.len() > 8
        || !matches!(result, 3 | 6..=9 | 11..=12 | 16..=21)
        || !std::iter::once(&result)
            .chain(args)
            .any(|&t| matches!(t, 16..=19))
    {
        return None;
    }
    fp_argument_registers(args)
}

pub(crate) fn fp_argument_registers(args:&[u64]) -> Option<Vec<u8>> {
    if args.len()>8 {return None;}
    let mut lane = 0;
    let mut regs = Vec::with_capacity(args.len());
    for &tag in args {
        let words = match tag {
            1007 => {
                lane = (lane + 1) & !1;
                2
            } // protected unsigned char *
            19 => 2,
            6..=9 | 11..=12 | 16..=18 | 20..=21 => 1,
            _ => return None,
        };
        regs.push(lane);
        lane += words;
        if lane > 8 {
            return None;
        }
    }
    Some(regs)
}

fn portable_public_type(type_tag: u64) -> bool {
    // Untrusted AOM tags must not control an unbounded subtraction loop.
    matches!(type_tag,16..=21) || matches!(type_tag % 1000, 1 | 2 | 3 | 5..=14) && type_tag/1000<=63
}

fn checked_range(offset: u64, size: u64, total: u64) -> Result<std::ops::Range<usize>, AomError> {
    let end = offset.checked_add(size).ok_or(AomError::BadSectionBounds)?;
    if end > total {
        return Err(AomError::BadSectionBounds);
    }
    let start = usize::try_from(offset).map_err(|_| AomError::BadSectionBounds)?;
    let end = usize::try_from(end).map_err(|_| AomError::BadSectionBounds)?;
    Ok(start..end)
}

/// Exact v6 symbol extent, including its counted tail.
pub fn symbol_wire_size(parameters:u64)->Result<u64,AomError> {
    128u64.checked_add(parameters.max(AOM_INLINE_PARAMETERS as u64).checked_mul(8)
        .ok_or(AomError::BadTableGeometry)?).ok_or(AomError::BadTableGeometry)
}

impl AomModule {
    pub(crate) fn symbol_offset(&self,index:usize)->Result<usize,AomError> {
        if index>=self.symbols.len(){return Err(AomError::BadSymbol);}
        let mut at=self.header.symbol_offset;
        for s in &self.symbols[..index] {
            at=at.checked_add(symbol_wire_size(s.parameter_types.len() as u64)?).ok_or(AomError::BadTableGeometry)?;
        }
        usize::try_from(at).map_err(|_|AomError::BadTableGeometry)
    }

    pub fn parse(bytes: &[u8]) -> Result<Self, AomError> {
        if bytes.len() < AOM_HEADER_SIZE as usize {
            return Err(AomError::Truncated);
        }
        if bytes.get(0..8) != Some(AOM_MAGIC.as_slice()) {
            return Err(AomError::BadMagic);
        }
        let version = read_u64(bytes, 8)?;
        if version != AOM_VERSION {
            return Err(AomError::UnsupportedVersion(version));
        }
        let header_size = read_u64(bytes, 16)?;
        if header_size != AOM_HEADER_SIZE {
            return Err(AomError::BadHeaderSize(header_size));
        }

        let header = AomHeader {
            total_size: read_u64(bytes, 24)?,
            code_offset: read_u64(bytes, 32)?,
            code_size: read_u64(bytes, 40)?,
            code_align: read_u64(bytes, 48)?,
            rodata_offset: read_u64(bytes, 56)?,
            rodata_size: read_u64(bytes, 64)?,
            rodata_align: read_u64(bytes, 72)?,
            symbol_offset: read_u64(bytes, 80)?,
            symbol_count: read_u64(bytes, 88)?,
            relocation_offset: read_u64(bytes, 96)?,
            relocation_count: read_u64(bytes, 104)?,
        };

        if header.total_size != bytes.len() as u64 {
            return Err(AomError::BadTotalSize);
        }
        if header.code_offset != AOM_HEADER_SIZE || header.code_size % 4 != 0 {
            return Err(AomError::BadSectionBounds);
        }
        if !aligned(header.code_offset, header.code_align)
            || header.code_align != 4
            || !aligned(header.rodata_offset, header.rodata_align)
            || header.rodata_align < 8
            || !aligned(header.symbol_offset, 8)
            || !aligned(header.relocation_offset, 8)
        {
            return Err(AomError::BadAlignment);
        }

        let code_range = checked_range(header.code_offset, header.code_size, header.total_size)?;
        let rodata_range = checked_range(header.rodata_offset, header.rodata_size, header.total_size)?;
        let code_end = header.code_offset.checked_add(header.code_size)
            .ok_or(AomError::BadSectionBounds)?;
        let rodata_end = header.rodata_offset.checked_add(header.rodata_size)
            .ok_or(AomError::BadSectionBounds)?;
        let literal_start=code_end.checked_add(7).ok_or(AomError::BadSectionBounds)? & !7;
        if header.rodata_offset != literal_start || header.symbol_offset < rodata_end
            || bytes[code_end as usize..literal_start as usize].iter().any(|&b|b!=0) {
            return Err(AomError::BadSectionBounds);
        }

        // Eight inline slots are a wire prefix, not an arity ceiling. Extra
        // parameter tags follow each symbol, bounded by the declared table end.
        let mut next_symbol = header.symbol_offset;
        if header.symbol_offset > header.relocation_offset
            || header.relocation_offset > header.total_size
            || header.symbol_count > (header.relocation_offset-header.symbol_offset)/AOM_SYMBOL_SIZE {
            return Err(AomError::BadTableGeometry);
        }
        for _ in 0..header.symbol_count {
            let base=usize::try_from(next_symbol).map_err(|_|AomError::BadTableGeometry)?;
            let count=read_u64(bytes,base.checked_add(120).ok_or(AomError::BadTableGeometry)?)?;
            next_symbol=next_symbol.checked_add(symbol_wire_size(count)?).ok_or(AomError::BadTableGeometry)?;
            if next_symbol>header.relocation_offset {return Err(AomError::BadTableGeometry);}
        }
        if next_symbol != header.relocation_offset {return Err(AomError::BadTableGeometry);}
        let relocation_bytes = header.relocation_count.checked_mul(AOM_RELOCATION_SIZE)
            .ok_or(AomError::BadTableGeometry)?;
        let expected_total = header.relocation_offset.checked_add(relocation_bytes)
            .ok_or(AomError::BadTableGeometry)?;
        if expected_total > header.total_size {
            return Err(AomError::BadTableGeometry);
        }

        let interface = if expected_total < header.total_size {
            let offset=usize::try_from(expected_total).map_err(|_|AomError::BadInterface)?;
            let trailer=bytes.get(offset..).ok_or(AomError::BadInterface)?;
            if read_u64(trailer,32).map_err(|_|AomError::BadInterface)?==0 {return Err(AomError::BadInterface);}
            trailer
        } else { &[] };
        let public_type = |t:u64| portable_public_type(t)
            || (t%1000==4 && t/1000>0 && t/1000<=63);
        let mut symbols = Vec::new();
        let mut base_u64=header.symbol_offset;
        for index in 0..header.symbol_count {
            let base = usize::try_from(base_u64).map_err(|_| AomError::BadTableGeometry)?;
            let name_len = read_u64(bytes, base)?;
            if name_len == 0 || name_len > 63 {
                return Err(AomError::BadSymbol);
            }
            let name_len_usize = name_len as usize;
            let name_storage = bytes.get(base + 8..base + 72).ok_or(AomError::Truncated)?;
            if name_storage[name_len_usize..].iter().any(|byte| *byte != 0) {
                return Err(AomError::BadSymbol);
            }
            let name_bytes = &name_storage[..name_len_usize];
            let first = name_bytes[0];
            let first_ok = first == b'_' || first.is_ascii_alphabetic();
            let rest_ok = name_bytes[1..].iter()
                .all(|byte| *byte == b'_' || (*byte).is_ascii_alphanumeric());
            if !first_ok || !rest_ok {
                return Err(AomError::BadSymbol);
            }
            let name = std::str::from_utf8(name_bytes).map_err(|_| AomError::BadSymbol)?.to_owned();
            if symbols.iter().any(|symbol: &AomSymbol| symbol.name.as_str() == name.as_str()) {
                return Err(AomError::DuplicateSymbol);
            }

            let binding = read_u64(bytes, base + 72)?;
            let kind = read_u64(bytes, base + 80)?;
            let section = read_u64(bytes, base + 88)?;
            let value = read_u64(bytes, base + 96)?;
            let size = read_u64(bytes, base + 104)?;
            let return_type = read_u64(bytes, base + 112)?;
            let argc = read_u64(bytes, base + 120)?;
            if !matches!(kind, AOM_SYMBOL_FUNCTION | AOM_SYMBOL_DATA | AOM_SYMBOL_FUNCTION_DECLARATION)
                || (kind==AOM_SYMBOL_FUNCTION_DECLARATION && (binding!=AOM_BINDING_IMPORT || interface.is_empty()))
                || !public_type(return_type)
                || (kind==AOM_SYMBOL_DATA && (argc!=0 || return_type<1000)) {
                return Err(AomError::BadSymbol);
            }
            match binding {
                AOM_BINDING_EXPORT | AOM_BINDING_INTERNAL => {
                    if (kind==AOM_SYMBOL_FUNCTION && (section != AOM_SECTION_CODE || value >= header.code_size || value % 4 != 0 || size>1 || (size==1 && argc==0)))
                        || (kind==AOM_SYMBOL_DATA && (section!=AOM_SECTION_STATIC || value!=index || size==0)) {
                        return Err(AomError::BadSymbol);
                    }
                }
                AOM_BINDING_IMPORT => {
                    if section != AOM_SECTION_UNDEFINED || value != 0 || (kind==AOM_SYMBOL_DATA && size!=0) || (kind!=AOM_SYMBOL_DATA && (size>1 || (size==1 && argc==0))) {
                        return Err(AomError::BadSymbol);
                    }
                }
                _ => return Err(AomError::BadSymbol),
            }
            let mut parameter_types = Vec::new();
            let checked_params = argc as usize;
            for p in 0..checked_params {
                let parameter_type = read_u64(bytes, base + 128 + p * 8)?;
                if parameter_type == 3 || (parameter_type != 4 && !public_type(parameter_type)) {
                    return Err(AomError::BadSymbol);
                }
                parameter_types.push(parameter_type);
            }
            if std::iter::once(&return_type).chain(&parameter_types).any(|&t| matches!(t,16..=21))
                && (size != 0 || kind != AOM_SYMBOL_FUNCTION
                    || soft_float_registers(return_type,&parameter_types).is_none()) {
                return Err(AomError::BadSymbol);
            }
            for p in checked_params..AOM_INLINE_PARAMETERS {
                if read_u64(bytes, base + 128 + p * 8)? != 0 {
                    return Err(AomError::BadSymbol);
                }
            }
            base_u64+=symbol_wire_size(argc)?;
            symbols.push(AomSymbol {
                name,
                binding,
                kind,
                section,
                value,
                size,
                return_type,
                parameter_types,
            });
        }

        let mut relocations = Vec::new();
        for index in 0..header.relocation_count {
            let base_u64 = header.relocation_offset + index * AOM_RELOCATION_SIZE;
            let base = usize::try_from(base_u64).map_err(|_| AomError::BadTableGeometry)?;
            let relocation = AomRelocation {
                section: read_u64(bytes, base)?,
                offset: read_u64(bytes, base + 8)?,
                width: read_u64(bytes, base + 16)?,
                kind: read_u64(bytes, base + 24)?,
                symbol_index: read_u64(bytes, base + 32)?,
                addend: read_u64(bytes, base + 40)? as i64,
            };
            if relocation.section != AOM_SECTION_CODE
                || relocation.width != 4
                || !matches!(relocation.kind,AOM_RELOC_CALL_PC22|2)
                || relocation.offset % 4 != 0
                || (match relocation.offset.checked_add(relocation.width) {
                    Some(end) => end > header.code_size,
                    None => true,
                })
                || relocation.symbol_index >= header.symbol_count
                || !symbols[relocation.symbol_index as usize].is_import()
                || symbols[relocation.symbol_index as usize].kind!=AOM_SYMBOL_FUNCTION
            {
                return Err(AomError::BadRelocation);
            }
            relocations.push(relocation);
        }

        if interface.is_empty() && symbols.iter().any(|s| !portable_public_type(s.return_type) || s.parameter_types.iter().any(|&t|!portable_public_type(t))) { return Err(AomError::BadInterface); }
        if !interface.is_empty() {
            use super::compiler_adapter::interfaces::{TypeEvidence,TypeLimits,TypeWork};
            let selected=super::compiler_run_config::CompilerRunConfig::from_environment()
                .map_err(|_|AomError::BadInterface)?;
            let mut work=TypeWork::new(selected.control_work as u64);
            let types=TypeEvidence::parse(interface,TypeLimits {bytes:bytes.len() as u64,
                declarations:interface.len() as u64/112,fields:interface.len() as u64/176,
                functions:symbols.len() as u64},&mut work)
                .map_err(|_|AomError::BadInterface)?;
            types.check_symbols(&symbols,&mut work).map_err(|_|AomError::BadInterface)?;
        }
        Ok(Self {
            interface: interface.to_vec(),
            header,
            code: bytes[code_range].to_vec(),
            rodata: bytes[rodata_range].to_vec(),
            symbols,
            relocations,
        })
    }

    pub fn symbol(&self, name: &str) -> Option<&AomSymbol> {
        self.symbols.iter().find(|symbol| symbol.name == name)
    }
}
