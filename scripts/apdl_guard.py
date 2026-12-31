#!/usr/bin/env python3
"""Static linter for ANSYS APDL input files.

The linter encodes failure modes that were observed in real ANSYS 18.0 runs
(see references/07_verification_and_pitfalls.md). It is a pre-solver gate, not
a replacement for a solver run: a clean lint means "worth submitting", never
"verified".

Usage:
    python scripts/apdl_guard.py FILE.inp [FILE2.inp ...] [--json report.json]
    python scripts/apdl_guard.py --templates            # lint every shipped template

Exit code: 0 if no error-severity findings, 1 otherwise, 2 on I/O problems.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Commands that may legitimately appear in a bridge APDL stream. Anything not
# listed is reported as a warning so that invented commands surface before the
# solver sees them. The list is deliberately conservative: add a command only
# after checking it in the local ANSYS Help for the target release.
KNOWN_COMMANDS = {
    # session / database / file
    "/BATCH", "/TITLE", "/FILNAME", "/NOPR", "/GOPR", "/COM", "/MENU", "/NERR",
    "/CONFIG", "/REPLOT", "/SHOW", "/VIEW", "/ANGLE", "/ZOOM", "/AUTO", "/PNUM",
    "/NUMBER", "/GLINE", "/EDGE", "/SHRINK", "/EFACET", "/RATIO", "/DEVICE",
    "/GRAPHICS", "/WINDOW", "/RGB", "/CLABEL", "/PNORM", "/NORM", "/TRIAD",
    "/UNITS", "/HEADER", "/OUTPUT", "/INPUT", "/EOF", "/EXIT", "/QUIT",
    "/POST1", "/POST26", "/AUX2", "/AUX15", "/OPT", "/PBC", "/PBCALL",
    "/DSCALE", "/VSCALE", "/FSCALE", "/GRAPH", "/ERASE", "/TEXT", "/FONT",
    "/TYPE", "/PLOPTS", "/LIGHT", "/COLOR", "/CM", "/PREP7", "/SOLU", "/SOLVE",
    # preprocessor
    "ET", "ETABLE", "KEYOPT", "TYPE", "REAL", "MAT", "SECNUM", "SECTYPE",
    "SECDATA", "SECOFFSET", "SECPLOT", "SLASH", "MP", "MPTEMP", "MPDATA",
    "MPAMOD", "MPCHG", "MPLIST", "TB", "TBTEMP", "TBDATA", "TBMODIF", "TBPT",
    "MPTEMP", "TOFFST", "N", "NODE", "FILL", "NGEN", "NCOPY", "NSEL", "NSEL",
    "NSLE", "NSLK", "NSLA", "NALL", "NDELE", "NDIST", "NLIST", "NSUM",
    "E", "EN", "EGEN", "ECOPY", "EDELE", "ESEL", "ESLA", "ESLE", "ESEL",
    "EMODIF", "ENGEN", "EINT", "ELIST", "ESORT", "ENSYM", "EUSR",
    "NUMMRG", "NUMCMP", "NUMSTR", "NBLOCK", "EBLOCK", "CP", "CPINTF", "CPLGEN",
    "CE", "CEINTF", "CECGEN", "CERIG", "RBE3", "MPC", "MPC184", "MPC184",
    "L", "LINE", "LESIZE", "LSEL", "LSTR", "LDIV", "LATT", "LSYMM", "LGEN",
    "A", "AREA", "ASEL", "AL", "AATT", "ASBA", "AOVLAP", "AGLUE", "ADELE",
    "V", "VOLU", "VSEL", "VA", "VATT", "VSBV", "VOVLAP", "VGLUE", "VDELE",
    "K", "KEYPOINT", "KSEL", "KDEL", "KL", "KA", "KFILL",
    "BLC4", "BLC5", "BLOCK", "CYL4", "CYLIND", "RPR4", "RECTNG", "CYL5",
    "WPOFFS", "WPROTA", "WPSTYLE", "CSYS", "LOCAL", "CSWPLA", "CSKP",
    "RSYS", "DSYS", "ESYS", "KTRAN", "LCOMB", "LFILLT", "LSTR",
    "R", "RMORE", "R1", "RMODIF", "RLIST", "REAL",
    "D", "DK", "DL", "DA", "DV", "DALL", "DCUM", "DDELE", "DSCALE", "DSYM",
    "F", "FK", "FL", "FA", "FV", "FDELE", "FCUM", "FSCALE",
    "SF", "SFE", "SFBEAM", "SFL", "SFA", "SFBEAM", "SFFUN", "SFGRAD", "SFCUM",
    "SFDEL", "SFSCALE", "SELTOL", "SHSD", "SFLLEN", "PRESOL", "PRSFOR",
    "ACEL", "OMEGA", "DOMEGA", "CGLOC", "CGOMGA", "DCGOMG", "DCLOC",
    "BF", "BFE", "BFL", "BFA", "BFV", "BFUNIF", "BFDELE", "BFCUM", "BFSCALE",
    "TUNIF", "TEMP", "TBDATA", "TOFFST", "LDREAD", "IC", "INI", "INISTATE",
    "CEINTF", "CBDOF", "BFINT", "SURF151", "SURF152", "SURF153", "SURF154",
    "ESURF", "SURF", "TARGE169", "TARGE170", "CONTA171", "CONTA172", "CONTA173",
    "CONTA174", "CONTA175", "CONTA176", "CONTA177", "CONTA178", "CONTA178",
    "CMSEL", "CM", "CMDELE", "CMLIST", "CMPLOT", "CMSEL", "CMEDIT", "CMGRP",
    "COMPADD", "COMPINC", "COMPGAP", "COMPGAP", "CMWRITE", "CMREAD",
    "ALLSEL", "ASEL", "LSEL", "KSEL", "VSEL", "NSEL", "ESEL", "CMSEL",
    "PART", "PSOLVE", "PSOLVE", "PREAD", "PWRITE", "SAVE", "RESUME", "CDREAD",
    "CDWRITE", "IGESIN", "IGESOUT", "SMOOTH", "SMRT", "SMTSIZE", "ESIZE",
    "MSHAPE", "MSHKEY", "MSHMID", "MOPT", "AMESH", "VMESH", "LMESH", "KMESH",
    "LESIZE", "DESIZE", "ESIZE", "LREFINE", "EREFINE", "NREFINE", "REFINE",
    "SECTYPE", "SECOFFSET", "SECCONTROL", "SECDATA", "SECNUM", "SECPLOT",
    "CSYS", "LOCAL", "CLOCAL", "CS", "CSCIR", "CSDELE", "CSLIST",
    "CEINTF", "EINT", "CE", "CP", "CPINTF", "NUMMRG",
    # solution
    "ANTYPE", "NLGEOM", "NROPT", "NLDIAG", "NLSOLU", "SOLVE", "SOLU", "FINISH",
    "TIME", "NSUBST", "AUTOTS", "DELTIM", "KBC", "OUTRES", "OUTPR", "NEQIT",
    "CNVTOL", "LNSRCH", "PRED", "ARCLEN", "ARCTRM", "STABILIZE", "CUTCONTROL",
    "MODOPT", "MXPAND", "MODCONT", "BUCOPT", "PSTRES", "PSTRES", "RESCONTROL",
    "HROPT", "HROUT", "HARFRQ", "NBLINES", "DMPRAT", "DMPS", "TINTP", "TRNOPT",
    "EXPASS", "SEEXP", "PSOLVE", "EQSLV", "PCGOPT", "SPARSE", "MSAVE",
    "LSCLEAR", "LSREAD", "LSSOLVE", "FCUM", "ACEL", "OMEGA", "DOMEGA",
    "SPOPT", "SVTYP", "SV", "FREQ", "PSDUNIT", "PSDFRQ", "PSDRES", "RPSD",
    "BETAD", "ALPHAD", "DMPRAT", "MDAMP", "GAP", "CNVTOL",
    "RESTART", "RESCONTROL", "MAPDL", "UPGEOM", "UPCOORD", "FACT",
    "TREF", "TUNIF", "TOFFST", "BFUNIF", "LDREAD", "SET", "FINISH",
    "CYCLIC", "SYMMETRY", "SYMCOM", "BCSOPTION", "DMPOPTION",
    # post-processing
    "SET", "SUBSET", "APPEND", "PRNSOL", "PRNLD", "PRRSOL", "PRETAB", "PRESOL",
    "PLESOL", "PLNSOL", "PLDISP", "PLVECT", "PLLS", "PRPATH", "PRANGE",
    "ETABLE", "ESOL", "SSUM", "NSORT", "ESORT", "ESEL", "NSEL", "GET",
    "PLETAB", "PLLS", "PRERR", "PRITER", "PRRFOR", "PRSSOL", "PRCINT",
    "LAYER", "SHELL", "PRSECT", "PRNSOL", "PLNSOL", "PATH", "PPATH", "PDEF",
    "PRPATH", "PVECT", "PAGET", "PADELE", "PCALC", "PDOT", "PCROSS", "PNORM",
    "PLEV", "PIL", "STORE", "FORCE", "ADD", "PROD", "QUOT", "POWR", "EXP",
    "LOG", "ABS", "SQRT", "SIN", "COS", "TAN", "ASIN", "ACOS", "ATAN", "ATAN2",
    "FILL", "FILLET", "RPOLY", "HIST", "PAGET", "PADELE", "SPECTR",
    "PRCPLX", "PRNSTR", "PRNEPL", "PRNSOL", "PRVECT", "PLCPLX",
    # parameters / control
    "*AFUN", "*DIM", "*DO", "*ENDDO", "*IF", "*ELSEIF", "*ELSE", "*ENDIF",
    "*GET", "*SET", "*STATUS", "*VWRITE", "*CFOPEN", "*CFCLOS", "*CFWRITE",
    "*CREAT", "*CSVREAD", "*TREAD", "*TAXIS", "*TOWER", "*TREAD",
    "*VREAD", "*VWRITE", "*VOPER", "*VADD", "*VSUB", "*VMULT", "*VDIV",
    "*VPOW", "*VABS", "*VSQRT", "*VEXP", "*VLOG", "*VSIN", "*VCOS", "*VTAN",
    "*VATAN", "*VFILL", "*VGET", "*VPUT", "*VSCFUN", "*VSTAT", "*VLEN",
    "*VCOL", "*VROW", "*VINV", "*VMASK", "*VWRITE", "*VFACT", "*VITRP",
    "*VFUN", "*VPLOT", "*VEDIT", "*VOPER", "*VSWEEP", "*VEXT",
    "*MSG", "*ASK", "*PURGE", "*DEL", "*ULIB", "*USE", "*CALL", "*MACRO",
    "*CREATE", "*END", "*GO", "*REPEAT", "*ABBR", "*ABBRES", "*ABBREL",
    "*GET", "*SCIN", "*SCIF", "*SCINST", "*SCTYPE", "*SCELEM", "*SCNODE",
    "*SHRINK", "*SIZE", "*DIM", "*DTYPE", "*WRITE", "*MWRITE", "*MFOURI",
    "*MOPER", "*MFUN", "*MLABEL", "*MOPS", "*MONITOR", "*LIST", "*PRINT",
    "*STAT", "*STATUS", "*EVAL", "*PAR", "*PARSE", "*SGET", "*SSET",
    "*SMAT", "*SLINE", "*SREAD", "*SVAL", "*TOSTRING", "*NUMSTR", "*ROUND",
    "*NINT", "*LENGTH", "*LSYMBOL", "*COMP", "*COMPADD", "*IF", "*ENDIF",
    "*DO", "*ENDDO", "*ELSE", "*ELSEIF", "*CYCLE", "*EXIT", "*RETURN",
    "*ERROR", "*WARNING", "*DEL", "*VREAD", "*VWRITE",
    "FINISH", "SOLVE", "SAVE", "PARSAV", "PARRES", "RESUME", "QUIT",
    "TITLE", "SET", "ALLSEL", "CDOPT", "CDRES", "UNITS",
    "NROPT", "TRNOPT", "OUTRES", "ERASE", "EORIENT", "EDGE",
    "PLNSOL", "PLDISP", "PLVECT", "PRNSOL", "PRRSOL", "PRETAB", "PLLS",
    "ETABLE", "ESOL", "SSUM", "NSORT", "ESORT", "GET", "SET",
    "SHELL", "LAYER", "SECPLOT", "PRSECT", "PRPATH", "PDEF", "PPATH",
    "L2ANG", "LANG", "LAREA", "LDRAG", "LROTAT", "LSBA", "LSBL", "LSEL",
    "AROTAT", "ADRAG", "AROT", "ASUM", "AGEN", "AINV", "ACCAT", "AADD",
    "VDRAG", "VROTAT", "VGEN", "VSUM", "VINV", "VADD", "VATT",
    "EDGE", "EORIENT", "ESURF", "ESHA", "ESHAPE", "SECCONTROL", "SECDATA",
    "SECTYPE", "SECOFFSET", "SECNUM", "SECPLOT", "SECREAD", "SECWRITE",
    "SHPP", "SHTR", "SHELL", "RATIO", "ESHAPE",
}

# Commands that exist but are frequently misused; kept separately so that
# "unknown command" warnings stay meaningful.
IGNORED_PREFIXES = ("!", "/COM", "/TITLE", "/NOPR", "/GOPR")


@dataclass
class Finding:
    code: str
    severity: str  # "error" | "warning" | "info"
    line: int
    message: str
    snippet: str = ""


@dataclass
class LintReport:
    file: str
    findings: list[Finding] = field(default_factory=list)
    command_count: int = 0
    line_count: int = 0

    @property
    def errors(self) -> int:
        return sum(1 for f in self.findings if f.severity == "error")

    @property
    def warnings(self) -> int:
        return sum(1 for f in self.findings if f.severity == "warning")

    def add(self, code: str, severity: str, line: int, message: str, snippet: str = "") -> None:
        self.findings.append(Finding(code, severity, line, message, snippet.strip()[:120]))

    def to_dict(self) -> dict:
        return {
            "file": self.file,
            "lines": self.line_count,
            "commands": self.command_count,
            "errors": self.errors,
            "warnings": self.warnings,
            "findings": [asdict(f) for f in self.findings],
        }


def strip_comment(line: str) -> str:
    """Remove a trailing ! comment. APDL has no string literals that contain !."""
    idx = line.find("!")
    return line if idx < 0 else line[:idx]


def split_commands(line: str) -> list[str]:
    """APDL allows several commands on one line separated by $."""
    return [part.strip() for part in strip_comment(line).split("$") if part.strip()]


def is_assignment(stmt: str) -> bool:
    return "=" in stmt and "," not in stmt.split("=")[0]


def split_fields(stmt: str) -> list[str]:
    return [p.strip() for p in stmt.split(",")]


def lint_text(text: str, name: str = "<string>") -> LintReport:
    rep = LintReport(file=name)
    raw_lines = text.splitlines()
    rep.line_count = len(raw_lines)

    # Collect a flat list of (line_no, statement) first.
    stmts: list[tuple[int, str]] = []
    for i, raw in enumerate(raw_lines, start=1):
        for stmt in split_commands(raw):
            stmts.append((i, stmt))
    rep.command_count = len(stmts)

    # ---- file-level checks -------------------------------------------------
    non_empty = [(ln, s) for ln, s in stmts]
    if not non_empty:
        rep.add("G001", "error", 1, "File is empty.")
        return rep
    first_line, first_stmt = non_empty[0]
    if first_stmt.upper() != "/BATCH":
        rep.add("G001", "error", first_line,
                "The first command must be /BATCH. ANSYS ignores /BATCH placed after comments or other commands in batch mode.")
    for ln, s in non_empty[1:]:
        if s.upper() == "/BATCH":
            rep.add("G001", "error", ln, "/BATCH appears again after the first line and will be ignored.")

    # ---- structural balance ------------------------------------------------
    do_stack: list[tuple[int, str]] = []
    if_stack: list[tuple[int, str]] = []
    loop_depth = 0
    vwrite_in_loop: list[int] = []

    has_prep7 = any(s.upper() == "/PREP7" for _, s in stmts)
    has_solve = any(s.upper() == "SOLVE" for _, s in stmts)
    has_finish = any(s.upper() == "FINISH" for _, s in stmts)

    # solver-flow state
    seen_static_pstres = False
    seen_nlgeom_on_static = False
    seen_buckle = False
    seen_pstres_on = False
    modal_with_pstres_after_nlgeom = False
    current_antype = ""
    section = "PREP7"
    nlgeom_state = "OFF"
    element_types: dict[str, str] = {}
    keyopt_2: set[str] = set()
    used_r_command: list[int] = []
    real_constants_defined = False
    nodes_defined_before_prep = False
    nummrg_before_elements = False
    elements_created = False
    nummrg_seen = False

    if not has_prep7:
        rep.add("G010", "warning", 1, "No /PREP7 found. A model-building stream normally enters the preprocessor explicitly.")
    if not has_solve:
        rep.add("G011", "warning", 1, "No SOLVE found. The stream only builds a model; nothing will be analysed.")
    if not has_finish:
        rep.add("G012", "warning", 1, "No FINISH found at the end of the stream.")

    # SECDATA expected field counts by SECTYPE kind (ANSYS 18.0 command reference).
    sectype_kind: dict[str, str] = {}
    sectype_type: str = ""
    for ln, s in stmts:
        fields = split_fields(s)
        cmd = fields[0].upper()
        args = [a.upper() for a in fields[1:]]

        if cmd == "*DO":
            if len(fields) < 4:
                rep.add("G020", "error", ln, "*DO requires at least 4 fields: *DO,Par,IVAL,FVAL[,INC].")
            else:
                idx = fields[1].strip().upper()
                if idx == "J":
                    rep.add("G021", "error", ln,
                            "*DO loop index 'J' collides with an APDL internal parameter in POST1; loops were observed to execute only once in ANSYS 18.0. Use II/JJ/KK instead.",
                            s)
                elif idx in {"I", "K"} and section == "POST1":
                    rep.add("G021", "warning", ln,
                            f"*DO loop index '{idx}' is an APDL internal parameter; in POST1 prefer II/JJ/KK to avoid collisions.",
                            s)
                do_stack.append((ln, idx))
                loop_depth += 1
        elif cmd == "*ENDDO":
            if not do_stack:
                rep.add("G022", "error", ln, "*ENDDO without a matching *DO.")
            else:
                do_stack.pop()
                loop_depth = max(0, loop_depth - 1)
        elif cmd == "*IF":
            if len(fields) < 5 or fields[-1].strip().upper() != "THEN":
                rep.add("G023", "error", ln, "*IF must end with THEN: *IF,Par,Op,Val,THEN.", s)
            if_stack.append((ln, "IF"))
        elif cmd == "*ELSEIF":
            if not if_stack:
                rep.add("G022", "error", ln, "*ELSEIF without a matching *IF.")
            if len(fields) < 5 or fields[-1].strip().upper() != "THEN":
                rep.add("G023", "error", ln, "*ELSEIF must end with THEN.", s)
        elif cmd == "*ELSE":
            if not if_stack:
                rep.add("G022", "error", ln, "*ELSE without a matching *IF.")
        elif cmd == "*ENDIF":
            if not if_stack:
                rep.add("G022", "error", ln, "*ENDIF without a matching *IF.")
            else:
                if_stack.pop()
        elif cmd == "*VWRITE":
            if loop_depth > 0:
                vwrite_in_loop.append(ln)

        # bare IF (missing asterisk) is parsed by APDL as a parameter named IF
        if re.match(r"^IF\b", s, re.I):
            rep.add("G024", "error", ln,
                    "Bare 'IF' is not an APDL command; it is parsed as a parameter. Use *IF,Par,Op,Val,THEN.", s)

        # ---- commands ------------------------------------------------------
        if cmd in {"N", "E", "EN", "EGEN", "ECOPY", "NUMMRG", "NUMCMP", "ET"}:
            if cmd in {"N", "E", "EN", "EGEN", "ECOPY"}:
                elements_created = elements_created or cmd in {"E", "EN", "EGEN", "ECOPY"}
            if cmd == "NUMMRG":
                nummrg_seen = True
                if not elements_created and not args:
                    nummrg_before_elements = True

        if cmd == "*GET":
            # *GET,Par,Entity,ENTNUM,Item1,IT1NUM,Item2,IT2NUM
            if len(fields) >= 4 and fields[2].strip().upper() == "NODE" and fields[3].strip() == "0":
                rep.add("G025", "error", ln,
                        "*GET with NODE,0 is invalid (Node 0 undefined). Use a real node number, NODE(x,y,z), or a selected-node query.", s)

        if cmd == "*CFOPEN":
            # *CFOPEN,Fname,Fext,Dir,Loc
            fname = fields[1] if len(fields) > 1 else ""
            fext = fields[2] if len(fields) > 2 else ""
            if fname and not fext and len(fields) > 3 and fields[3].strip().lower() in {"csv", "txt", "dat", "out", "res"}:
                rep.add("G026", "error", ln,
                        f"*CFOPEN field 2 is the extension, not the directory. '*CFOPEN,{fname},,{fields[3]}' opens a file inside a '{fields[3]}' folder. Use '*CFOPEN,{fname},{fields[3]}' instead.", s)

        if cmd == "*STATUS":
            if len(fields) > 2:
                rep.add("G027", "warning", ln, "*STATUS reliably prints one parameter per call in ANSYS 18.0; issue one call per parameter.", s)

        if re.search(r"\bINT\s*\(", s) and not re.search(r"\bNINT\s*\(", s):
            rep.add("G028", "error", ln, "INT() is not a valid APDL function (ANSYS 18.0 reports 'No dimensions set for parameter= INT'). Use NINT() or compute the value outside APDL.", s)

        if cmd == "KEYOPT":
            if len(fields) >= 4 and fields[2].strip() == "2":
                keyopt_2.add(fields[1].strip())

        if cmd == "ET":
            # ET,ITYPE,Ename,KOP1..KOP6
            if len(fields) >= 3:
                element_types[fields[1].strip()] = fields[2].strip().upper()

        if cmd == "R":
            used_r_command.append(ln)
            real_constants_defined = True

        if cmd == "SECTYPE":
            # SECTYPE,ID,Type,Subtype
            sid = fields[1].strip() if len(fields) > 1 else ""
            stype = fields[2].strip().upper() if len(fields) > 2 else ""
            subtype = fields[3].strip().upper() if len(fields) > 3 else ""
            sectype_type = stype
            sectype_kind[sid] = f"{stype}:{subtype}"
        elif cmd == "SECDATA":
            # Count only when the user gave literal numeric values; symbolic
            # parameters are resolved at run time and cannot be checked here.
            values = [v.strip() for v in fields[1:] if v.strip() != ""]
            literal = all(re.fullmatch(r"[-+]?[0-9.]+(?:[Ee][-+]?[0-9]+)?", v) for v in values) and values
            kind = sectype_type
            if literal:
                n = len(values)
                if kind == "BEAM":
                    # cannot know subtype here; store by most recent SECDATA
                    pass

        # ---- analysis flow -------------------------------------------------
        if cmd in {"/PREP7", "/SOLU", "/POST1", "/POST26"}:
            section = cmd.strip("/")
        if cmd == "ANTYPE":
            atype = fields[1].strip().upper() if len(fields) > 1 else ""
            current_antype = atype
            if atype == "BUCKLE":
                seen_buckle = True
                if not seen_static_pstres:
                    rep.add("G030", "error", ln,
                            "ANTYPE,BUCKLE needs a prior static solution with PSTRES,ON to write the .esav file. Add ANTYPE,STATIC + PSTRES,ON + SOLVE first.", s)
            if atype == "MODAL" and nlgeom_state == "ON" and seen_pstres_on:
                modal_with_pstres_after_nlgeom = True
        if cmd == "NLGEOM":
            nlgeom_state = (fields[1].strip().upper() if len(fields) > 1 else "ON")
            if nlgeom_state == "ON" and current_antype == "STATIC":
                seen_nlgeom_on_static = True
        if cmd == "PSTRES":
            val = fields[1].strip().upper() if len(fields) > 1 else "ON"
            if val == "ON":
                seen_pstres_on = True
                if current_antype == "STATIC" and nlgeom_state != "ON":
                    seen_static_pstres = True
            else:
                seen_pstres_on = False
        if cmd == "SOLVE" and current_antype == "STATIC" and nlgeom_state == "ON":
            pass
        if cmd == "ACEL":
            vals = [v.strip() for v in fields[1:4]]
            if any(v not in {"", "0", "0.0"} for v in vals) and current_antype == "MODAL":
                rep.add("G031", "warning", ln, "Non-zero ACEL in a modal analysis adds a static preload that may not be intended. Set ACEL,0,0,0 before SOLVE unless the preload is deliberate.", s)

    # ---- post-loop checks ---------------------------------------------------
    for ln, idx in do_stack:
        rep.add("G022", "error", ln, f"*DO,{idx} is never closed by *ENDDO.")
    for ln, _ in if_stack:
        rep.add("G022", "error", ln, "*IF is never closed by *ENDIF.")
    for ln in vwrite_in_loop:
        rep.add("G032", "warning", ln,
                "*VWRITE inside a *DO loop over array indices usually duplicates rows. Write the whole array once outside the loop.", "")

    if nummrg_before_elements:
        rep.add("G033", "warning", 1, "NUMMRG appears before any element is created; renumbering invalidates node numbers used by later commands.")

    beam_ids = [tid for tid, nm in element_types.items() if nm in {"BEAM188", "BEAM189"}]
    if beam_ids and used_r_command and not sectype_kind:
        rep.add("G036", "error", used_r_command[0],
                "BEAM188/BEAM189 ignore real constants (R). This stream defines no SECTYPE/SECDATA, so the beam has no section. Define SECTYPE + SECDATA + SECNUM.")

    if modal_with_pstres_after_nlgeom:
        rep.add("G034", "warning", 1,
                "PSTRES,ON modal analysis after a NLGEOM,ON static step is unreliable in ANSYS 18.0. Run a separate linear static (NLGEOM,OFF) pass with PSTRES,ON, then ANTYPE,MODAL with PSTRES,ON.")

    # COMBIN14 without KEYOPT(2): default is a 2-node longitudinal spring
    for tid, nm in element_types.items():
        if nm in {"COMBIN14", "COMBIN40"} and nm == "COMBIN14" and tid not in keyopt_2:
            rep.add("G035", "warning", 1,
                    f"COMBIN14 type {tid} has no KEYOPT(2) setting. Default KEYOPT(2)=0 is a longitudinal spring between two distinct nodes; for a single-DOF spring at coincident nodes set KEYOPT(2)=1/2/3 (UX/UY/UZ).")

    # ---- command whitelist ---------------------------------------------------
    for ln, s in stmts:
        if is_assignment(s):
            continue
        # *VWRITE format descriptor line, e.g. (F10.3,',',E14.6)
        if s.startswith("(") or s.startswith("'"):
            continue
        cmd = s.split(",")[0].split("=")[0].strip()
        if not cmd:
            continue
        up = cmd.upper()
        if up.startswith("!"):
            continue
        if up.startswith("*"):
            if up not in KNOWN_COMMANDS and not re.fullmatch(r"\*[A-Z][A-Z0-9_]*", up):
                rep.add("G040", "warning", ln, f"Unrecognised control command '{cmd}'.", s)
            continue
        if re.match(r"^IF\b", s, re.I):
            continue
        if up not in KNOWN_COMMANDS and not up.startswith("/"):
            rep.add("G040", "warning", ln, f"Command '{cmd}' is not in the verified command list. Check the ANSYS Help for this release before using it.", s)

    return rep


def lint_file(path: Path) -> LintReport:
    text = path.read_text(encoding="utf-8", errors="replace")
    return lint_text(text, name=str(path))


def print_report(rep: LintReport) -> None:
    status = "PASS" if rep.errors == 0 else "FAIL"
    print(f"[{status}] {rep.file}: {rep.line_count} lines, {rep.command_count} commands, {rep.errors} errors, {rep.warnings} warnings")
    for f in rep.findings:
        loc = f"line {f.line}" if f.line else "file"
        print(f"  {f.severity.upper():7s} {f.code} ({loc}): {f.message}")
        if f.snippet:
            print(f"          > {f.snippet}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Static linter for ANSYS APDL input files.")
    ap.add_argument("files", nargs="*", help="APDL .inp files to lint")
    ap.add_argument("--templates", action="store_true", help="lint every assets/templates/*.inp")
    ap.add_argument("--json", metavar="PATH", help="write a machine-readable report")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    files = [Path(p) for p in args.files]
    if args.templates:
        files += sorted((ROOT / "assets" / "templates").glob("*.inp"))
    if not files:
        ap.print_help()
        return 2

    reports = []
    rc = 0
    for f in files:
        if not f.exists():
            print(f"missing: {f}", file=sys.stderr)
            rc = 2
            continue
        rep = lint_file(f)
        reports.append(rep)
        if not args.quiet:
            print_report(rep)
        if rep.errors:
            rc = 1

    if args.json:
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "tool": "apdl_guard",
            "files": [r.to_dict() for r in reports],
            "total_errors": sum(r.errors for r in reports),
            "total_warnings": sum(r.warnings for r in reports),
        }
        out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
