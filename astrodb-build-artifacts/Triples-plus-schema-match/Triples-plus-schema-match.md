# AstroDB Schema Match: UltracoolSheet - Triples+.csv

**Source file:** `raw-data/UltracoolSheet - Triples+.csv`
**UltracoolSheet tab:** Triples+
**Columns:** 162

| Input Column | Description | Units | Type | DB Table | DB Field | Confidence | Notes |
|---|---|---|---|---|---|---|---|
| `name` | unique object name that is identical to the one used in Main tab | — | `str` | CompanionRelationships | `source` | 🟢 High | System name; must exist in Sources (from Main tab). |
| `nblank_tri` | Number of blank cells in the Triples+ tab for this object. | — | `int64` | — | `—` | ⚪ Ignored | Editor bookkeeping (blank cell count). |
| `ra_j2000_formula` | same ra_j2000_formula as in the Main tab, populated using a VLOOKUP() formula | deg | `float64` | — | `—` | ⚪ Ignored | Duplicated from Main. |
| `dec_j2000_formula` | same dec_j2000_formula as in the Main tab, populated using a VLOOKUP() formula | deg | `float64` | — | `—` | ⚪ Ignored | Duplicated from Main. |
| `source_j2000_formula` | same source_j2000_formula as in the Main tab, populated using a VLOOKUP() formula | — | `str` | — | `—` | ⚪ Ignored | Duplicated from Main. |
| `multiplesystem_unresolved_in_this_table` | same multiplesystem_unresolved_in_this_table as in the Main tab, populated using a VLOOKUP() formula | — | `str` | — | `—` | ⚪ Ignored | Duplicated from Main. |
| `type_TripQuad` | Evidence for high-order multiplicity, broken down by subcomponents when relevant. Example: "A-B: visual; astrom \ | B: over-massive" means that the A-B multiplicity is observed visually and through astrometric perturbations, and the multiplicity of B is established by the total mass in B being too high to explain without at least one additional unresolved component | `—` | CompanionRelationships | `relationship` | 🟢 High | Companion type (visual/spectroscopic/etc.). |
| `DeltaJ_MKO_21` | J-band (MKO system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJerr_MKO_21` | uncertainty in DeltaJ_MKO_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJ_MKO_31` | J-band (MKO system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJerr_MKO_31` | uncertainty in DeltaJ_MKO_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJ_MKO_32` | J-band (MKO system) magnitude difference of the 3rd brightest component to the 2nd brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJerr_MKO_32` | uncertainty in DeltaJ_MKO_32 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJ_MKO_41` | J-band (MKO system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJerr_MKO_41` | uncertainty in DeltaJ_MKO_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaJ_MKO_TripQuad` | reference for DeltaJ_MKO measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaH_MKO_21` | H-band (MKO system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaHerr_MKO_21` | uncertainty in DeltaH_MKO_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaH_MKO_31` | H-band (MKO system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaHerr_MKO_31` | uncertainty in DeltaH_MKO_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaH_MKO_32` | H-band (MKO system) magnitude difference of the 3rd brightest component to the 2nd brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaHerr_MKO_32` | uncertainty in DeltaH_MKO_32 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaH_MKO_41` | H-band (MKO system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaHerr_MKO_41` | uncertainty in DeltaH_MKO_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaH_MKO_TripQuad` | reference for DeltaH_MKO measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaK_MKO_21` | K-band (MKO system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKerr_MKO_21` | uncertainty in DeltaK_MKO_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaK_MKO_31` | K-band (MKO system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKerr_MKO_31` | uncertainty in DeltaK_MKO_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaK_MKO_32` | K-band (MKO system) magnitude difference of the 3rd brightest component to the 2nd brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKerr_MKO_32` | uncertainty in DeltaK_MKO_32 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaK_MKO_41` | K-band (MKO system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKerr_MKO_41` | uncertainty in DeltaK_MKO_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaK_MKO_TripQuad` | reference for DeltaK_MKO measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaLp_MKO_21` | Lp-band (MKO system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaLperr_MKO_21` | uncertainty in DeltaLp_MKO_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaLp_MKO_31` | Lp-band (MKO system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaLperr_MKO_31` | uncertainty in DeltaLp_MKO_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaLp_MKO_32` | Lp-band (MKO system) magnitude difference of the 3rd brightest component to the 2nd brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaLperr_MKO_32` | uncertainty in DeltaLp_MKO_32 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaLp_MKO_41` | Lp-band (MKO system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaLperr_MKO_41` | uncertainty in DeltaLp_MKO_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaLp_MKO_TripQuad` | reference for DeltaLp_MKO measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaJ_2MASS_21` | J-band (2MASS system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJerr_2MASS_21` | uncertainty in DeltaJ_2MASS_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJ_2MASS_31` | J-band (2MASS system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJerr_2MASS_31` | uncertainty in DeltaJ_2MASS_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJ_2MASS_32` | J_2MASS_TripQuad-band (MKO system) magnitude difference of the 3rd brightest component to the 2nd brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJerr_2MASS_32` | uncertainty in DeltaJ_2MASS_32 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJ_2MASS_41` | J-band (2MASS system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaJerr_2MASS_41` | uncertainty in DeltaJ_2MASS_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaJ_2MASS_TripQuad` | reference for DeltaJ_2MASS measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaH_2MASS_21` | H-band (2MASS system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaHerr_2MASS_21` | uncertainty in DeltaH_2MASS_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaH_2MASS_31` | H-band (2MASS system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaHerr_2MASS_31` | uncertainty in DeltaH_2MASS_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaH_2MASS_32` | H_2MASS_TripQuad-band (MKO system) magnitude difference of the 3rd brightest component to the 2nd brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaHerr_2MASS_32` | uncertainty in DeltaH_2MASS_32 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaH_2MASS_41` | H-band (2MASS system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaHerr_2MASS_41` | uncertainty in DeltaH_2MASS_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaH_2MASS_TripQuad` | reference for DeltaH_2MASS measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaKs_2MASS_21` | Ks-band (2MASS system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKserr_2MASS_21` | uncertainty in DeltaKs_2MASS_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKs_2MASS_31` | Ks-band (2MASS system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKserr_2MASS_31` | uncertainty in DeltaKs_2MASS_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKs_2MASS_32` | Ks_2MASS_TripQuad-band (MKO system) magnitude difference of the 3rd brightest component to the 2nd brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKserr_2MASS_32` | uncertainty in DeltaKs_2MASS_32 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKs_2MASS_41` | Ks-band (2MASS system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaKserr_2MASS_41` | uncertainty in DeltaKs_2MASS_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaKs_2MASS_TripQuad` | reference for DeltaKs_2MASS measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaF814W_21` | F814W-band (HST/NICMOS system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF814Werr_21` | uncertainty in DeltaF814W_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF814W_31` | F814W-band (HST/NICMOS system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF814Werr_31` | uncertainty in DeltaF814W_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF814W_32` | F814W_TripQuad-band (MKO system) magnitude difference of the 3rd brightest component to the 2nd brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF814Werr_32` | uncertainty in DeltaF814W_32 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF814W_41` | F814W-band (HST/NICMOS system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF814Werr_41` | uncertainty in DeltaF814W_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaF814W_TripQuad` | reference for DeltaF814W measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaF850LP_21` | F850LP-band (HST/NICMOS system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF850LPerr_21` | uncertainty in DeltaF850LP_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF850LP_31` | F850LP-band (HST/NICMOS system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF850LPerr_31` | uncertainty in DeltaF850LP_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF850LP_41` | F850LP-band (HST/NICMOS system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF850LPerr_41` | uncertainty in DeltaF850LP_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaF850LP_TripQuad` | reference for DeltaF850LP measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaF110W_21` | F110W-band (HST/NICMOS system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF110Werr_21` | uncertainty in DeltaF110W_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF110W_31` | F110W-band (HST/NICMOS system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF110Werr_31` | uncertainty in DeltaF110W_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF110W_41` | F110W-band (HST/NICMOS system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF110Werr_41` | uncertainty in DeltaF110W_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaF110W_TripQuad` | reference for DeltaF110W measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `DeltaF170M_21` | F170M-band (HST/NICMOS system) magnitude difference of the 2nd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF170Merr_21` | uncertainty in DeltaF170M_21 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF170M_31` | F170M-band (HST/NICMOS system) magnitude difference of the 3rd brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF170Merr_31` | uncertainty in DeltaF170M_31 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF170M_41` | F170M-band (HST/NICMOS system) magnitude difference of the 4th brightest component to the brightest component | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `DeltaF170Merr_41` | uncertainty in DeltaF170M_41 | mag | `float64` | CompanionParameters | `parameter='delta_<band>',value/error` | 🟢 High | Delta magnitude in the given band (companion vs primary). |
| `ref_DeltaF170M_TripQuad` | reference for DeltaF170M measurements | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `spt_1` | spectral type of the brightest component | — | `str` | CompanionParameters | `parameter='spt_<component>',value` | 🟢 High |  |
| `spt_2` | spectral type of the 2nd brightest component | — | `str` | CompanionParameters | `parameter='spt_<component>',value` | 🟢 High |  |
| `spt_3` | spectral type of the 3rd brightest component | — | `str` | CompanionParameters | `parameter='spt_<component>',value` | 🟢 High |  |
| `spt_4` | spectral type of the 4th brightest component | — | `float64` | CompanionParameters | `parameter='spt_<component>',value` | 🟢 High |  |
| `sptnum_1` | numerical spectral type of the brightest component (M6=6, L0=10, T0=20; negative numbers indicate subdwarfs) | — | `float64` | CompanionParameters | `parameter='sptnum_<component>'` | 🟢 High |  |
| `sptnumerr_1` | uncertainty in sptnum_1 | — | `float64` | CompanionParameters | `parameter='sptnum_<component>'` | 🟢 High |  |
| `sptnum_2` | numerical spectral type of the 2nd brightest component (M6=6, L0=10, T0=20; negative numbers indicate subdwarfs) | — | `float64` | CompanionParameters | `parameter='sptnum_<component>'` | 🟢 High |  |
| `sptnumerr_2` | uncertainty in sptnum_2 | — | `float64` | CompanionParameters | `parameter='sptnum_<component>'` | 🟢 High |  |
| `sptnum_3` | numerical spectral type of the 3rd brightest component (M6=6, L0=10, T0=20; negative numbers indicate subdwarfs) | — | `float64` | CompanionParameters | `parameter='sptnum_<component>'` | 🟢 High |  |
| `sptnumerr_3` | uncertainty in sptnum_3 | — | `float64` | CompanionParameters | `parameter='sptnum_<component>'` | 🟢 High |  |
| `sptnum_4` | numerical spectral type of the 4th brightest component (M6=6, L0=10, T0=20; negative numbers indicate subdwarfs) | — | `float64` | CompanionParameters | `parameter='sptnum_<component>'` | 🟢 High |  |
| `sptnumerr_4` | uncertainty in sptnum_4 | — | `float64` | CompanionParameters | `parameter='sptnum_<component>'` | 🟢 High |  |
| `ref_spt_TripQuad` | Reference for resolved spectral type classifications | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `spt_method_TripQuad` | Reference for resolved spectral type classifications: Opt-direct (directly measured from optical spectra); IR-decomp (derived from IR template spectra; usually constrained by photometry); etc. | — | `str` | CompanionParameters | `comments` | 🟡 Medium | Spectral-type derivation method. |
| `grav_1` | surface gravity classification of the brightest component | — | `float64` | CompanionParameters | `parameter='grav_<component>'` | 🟢 High |  |
| `grav_2` | surface gravity classification of the 2nd brightest component | — | `float64` | CompanionParameters | `parameter='grav_<component>'` | 🟢 High |  |
| `grav_3` | surface gravity classification of the 3rd brightest component | — | `float64` | CompanionParameters | `parameter='grav_<component>'` | 🟢 High |  |
| `grav_4` | surface gravity classification of the 4th brightest component | — | `float64` | CompanionParameters | `parameter='grav_<component>'` | 🟢 High |  |
| `ref_grav_TripQuad` | Reference for resolved surface gravity classifications | — | `float64` | CompanionParameters | `reference` | 🟢 High |  |
| `sep_21` | separation of the brightest and 2nd brightest components binary at epoch_TripQuad, usually the discovery epoch | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `seperr_21` | uncertainty in sep_21 | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `sep_31` | separation of the brightest and 3rd brightest components binary at epoch_TripQuad, usually the discovery epoch | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `seperr_31` | uncertainty in sep_31 | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `sep_41` | separation of the brightest and 4th brightest components binary at epoch_TripQuad, usually the discovery epoch | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `seperr_41` | uncertainty in sep_41 | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `sep_32` | separation of the 2nd brightest and 3rd brightest components binary at epoch_TripQuad, usually the discovery epoch | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `seperr_32` | uncertainty in sep_32 | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `sep_42` | separation of the 2nd brightest and 4th brightest components binary at epoch_TripQuad, usually the discovery epoch | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `seperr_42` | uncertainty in sep_42 | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `sep_43` | separation of the 3rd brightest and 4th brightest components binary at epoch_TripQuad, usually the discovery epoch | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `seperr_43` | uncertainty in sep_43 | mas | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `epoch_TripQuad` | epoch of the quoted separation measurements | UT | `str` | CompanionRelationships | `comments` | 🟡 Medium | Observation epoch of the separation measurement; packed into comments. |
| `ref_epoch_TripQuad` | References for the separation measurements | — | `str` | CompanionRelationships | `reference` | 🟢 High |  |
| `dist_formula` | same dist_formula as in the Main tab, populated using a VLOOKUP() formula | pc | `float64` | — | `—` | ⚪ Ignored | Duplicated from Main. |
| `disterr_formula` | same disterr_formula as in the Main tab, populated using a VLOOKUP() formula | pc | `float64` | — | `—` | ⚪ Ignored | Duplicated from Main. |
| `dist_formula_source` | same dist_formula_source as in the Main tab, populated using a VLOOKUP() formula | — | `str` | — | `—` | ⚪ Ignored | Duplicated from Main. |
| `sepAU_21_formula` | separation between the brightest and 2nd brightest components at epoch_TripQuad (usually the discovery epoch) computed using dist_formula | — | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `sepAUerr_21_formula` | uncertainty in sepAU_21_formula | — | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `sepAU_32_formula` | separation between the 2nd brightest and 3rd brightest components at epoch_TripQuad (usually the discovery epoch) computed using dist_formula | — | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `sepAUerr_32_formula` | uncertainty in sepAU_32_formula | — | `float64` | CompanionRelationships | `projected_separation_arcsec / _error` | 🟢 High | Pairwise separation (one row per component pair). |
| `orbitqual_dlogM_21` | orbit quality metric: delta(log(Mtot)) = difference between the top and bottom of the 1-sigma interval of the measured a^3/P^2 (i.e., the error in Mtot excluding the uncertainty due to parallax) [colorized by quality level: good, marginal, poor] | — | `float64` | CompanionParameters | `parameter='orbitqual_*'` | 🟡 Medium |  |
| `orbitqual_de_21` | orbit quality metric: delta(e) = difference between the top and bottom of the 1-sigma interval of the measured eccentricity [colorized by quality level: good, marginal, poor] | — | `float64` | CompanionParameters | `parameter='orbitqual_*'` | 🟡 Medium |  |
| `orbitqual_dtobs_21` | orbit quality metric: Delta(t_obs)/P = fraction of the orbital period that the orbit observations cover (P is the median orbital period) [colorized by quality level: good, marginal, poor] | — | `float64` | CompanionParameters | `parameter='orbitqual_*'` | 🟡 Medium |  |
| `orbitqual_status_21_formula` | final assessment of the orbit quality (good, marginal, or poor) based on the above three metrics and using the same decision tree as in Dupuy & Liu (2017) | — | `str` | CompanionParameters | `parameter='orbitqual_*'` | 🟡 Medium |  |
| `ref_orbit_TripQuad_21` | Reference for the orbit fit used to compute the quality metrics | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `orbitqual_dlogM_32` | orbit quality metric: delta(log(Mtot)) = difference between the top and bottom of the 1-sigma interval of the measured a^3/P^2 (i.e., the error in Mtot excluding the uncertainty due to parallax) [colorized by quality level: good, marginal, poor] | — | `float64` | CompanionParameters | `parameter='orbitqual_*'` | 🟡 Medium |  |
| `orbitqual_de_32` | orbit quality metric: delta(e) = difference between the top and bottom of the 1-sigma interval of the measured eccentricity [colorized by quality level: good, marginal, poor] | — | `float64` | CompanionParameters | `parameter='orbitqual_*'` | 🟡 Medium |  |
| `orbitqual_dtobs_32` | orbit quality metric: Delta(t_obs)/P = fraction of the orbital period that the orbit observations cover (P is the median orbital period) [colorized by quality level: good, marginal, poor] | — | `float64` | CompanionParameters | `parameter='orbitqual_*'` | 🟡 Medium |  |
| `orbitqual_status_32_formula` | final assessment of the orbit quality (good, marginal, or poor) based on the above three metrics and using the same decision tree as in Dupuy & Liu (2017) | — | `str` | CompanionParameters | `parameter='orbitqual_*'` | 🟡 Medium |  |
| `ref_orbit_TripQuad_32` | Reference for the orbit fit used to compute the quality metrics | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `J_MKO_1_formula` | resolved apparent magnitude in the J band (MKO system) of the primary component in the system | mag | `float64` | CompanionParameters | `parameter='<band>_<component>',value,unit='mag'` | 🟢 High |  |
| `Jerr_MKO_1_formula` | uncertainty in J_MKO_1_formula | mag | `float64` | CompanionParameters | `parameter='<band>_<component>',value,unit='mag'` | 🟢 High |  |
| `ref_J_MKO_1_formula` | combined references for J_MKO_1_formula | — | `str` | CompanionParameters | `reference` | 🟢 High |  |
| `K_MKO_1_formula` | resolved apparent magnitude in the K band (MKO system) of the primary component in the system | mag | `float64` | CompanionParameters | `parameter='<band>_<component>',value,unit='mag'` | 🟢 High |  |
| `Kerr_MKO_1_formula` | uncertainty in K_MKO_1_formula | mag | `float64` | CompanionParameters | `parameter='<band>_<component>',value,unit='mag'` | 🟢 High |  |
| `ref_K_MKO_1_formula` | combined references for K_MKO_1_formula | — | `float64` | CompanionParameters | `reference` | 🟢 High |  |
| `J_2MASS_1_formula` | resolved apparent magnitude in the J band (2MASS system) of the primary component in the system | mag | `float64` | CompanionParameters | `parameter='<band>_<component>',value,unit='mag'` | 🟢 High |  |
| `Jerr_2MASS_1_formula` | uncertainty in J_2MASS_1_formula | mag | `float64` | CompanionParameters | `parameter='<band>_<component>',value,unit='mag'` | 🟢 High |  |
| `ref_J_2MASS_1_formula` | combined references for J_2MASS_1_formula | — | `float64` | CompanionParameters | `reference` | 🟢 High |  |
| `Ks_2MASS_1_formula` | resolved apparent magnitude in the Ks band (2MASS system) of the primary component in the system | mag | `float64` | CompanionParameters | `parameter='<band>_<component>',value,unit='mag'` | 🟢 High |  |
| `Kserr_2MASS_1_formula` | uncertainty in Ks_2MASS_1_formula | mag | `float64` | CompanionParameters | `parameter='<band>_<component>',value,unit='mag'` | 🟢 High |  |
| `ref_Ks_2MASS_1_formula` | combined references for Ks_2MASS_1_formula | — | `str` | CompanionParameters | `reference` | 🟢 High |  |

## Summary

- **High**: 144
- **Medium**: 10
- **Ignored**: 8

## Lookup Table Checklist

### ParameterList

| parameter |
|---|
| `J_2MASS_component_mag` |
| `J_MKO_component_mag` |
| `Jerr_2MASS_component_mag` |
| `Jerr_MKO_component_mag` |
| `K_MKO_component_mag` |
| `Kerr_MKO_component_mag` |
| `Ks_2MASS_component_mag` |
| `Kserr_2MASS_component_mag` |
| `delta_magnitude` |
| `spt_component` |

