# Column Information: UltracoolSheet - Binaries.csv

**File:** `UltracoolSheet - Binaries.csv`
**Format:** csv
**Reader:** pandas
**Rows:** 177
**Columns:** 104

| Column | Description | Units | Type |
|--------|-------------|-------|------|
| `name` | unique object name that is identical to the one used in Main tab | — | `str` |
| `nblank_bin` | Number of blank cells in the Binaries tab for this object. | — | `int64` |
| `ra_j2000_formula` | same ra_j2000_formula as in the Main tab, populated using a VLOOKUP() formula | deg | `float64` |
| `dec_j2000_formula` | same dec_j2000_formula as in the Main tab, populated using a VLOOKUP() formula | deg | `float64` |
| `source_j2000_formula` | same source_j2000_formula as in the Main tab, populated using a VLOOKUP() formula | — | `str` |
| `multiplesystem_unresolved_in_this_table` | same multiplesystem_unresolved_in_this_table as in the Main tab, populated using a VLOOKUP() formula | — | `str` |
| `designation_binary` | string that describes the pair of objects in this row (e.g., AB for a free-floating binary; BC or Bab for a pair of objects in a hierarchical triple; etc.) | — | `str` |
| `type_binary` | one or more strings indicating the evidence that this is a binary: visual = spatially resolved via imaging; astrom = astrometrically variable in combined-light imaging; accel = 7-parameter fit in Gaia; interf = resolved via interferometric imaging; single-lined RV variable (SB1); double-lined spectrum (SB2); eclipsing binary (EB) | — | `str` |
| `DeltaY_MKO` | Y-band (MKO system) magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaYerr_MKO` | uncertainty in DeltaY_MKO | mag | `float64` |
| `ref_DeltaY_MKO` | reference for DeltaY_MKO | — | `str` |
| `DeltaJ_MKO` | J-band (MKO system) magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaJerr_MKO` | uncertainty in DeltaJ_MKO | mag | `float64` |
| `ref_DeltaJ_MKO` | reference for DeltaJ_MKO | — | `str` |
| `DeltaH_MKO` | H-band (MKO system) magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaHerr_MKO` | uncertainty in DeltaH_MKO | mag | `float64` |
| `ref_DeltaH_MKO` | reference for DeltaH_MKO | — | `str` |
| `DeltaK_MKO` | K-band (MKO system) magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaKerr_MKO` | uncertainty in DeltaK_MKO | mag | `float64` |
| `ref_DeltaK_MKO` | reference for DeltaK_MKO | — | `str` |
| `DeltaLp_MKO` | L'-band (MKO system) magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaLperr_MKO` | uncertainty in DeltaLp_MKO | mag | `float64` |
| `ref_DeltaLp_MKO` | reference for DeltaLp_MKO | — | `str` |
| `DeltaJ_2MASS` | J-band (2MASS system) magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaJerr_2MASS` | uncertainty in DeltaJ_2MASS | mag | `float64` |
| `ref_DeltaJ_2MASS` | reference for DeltaJ_2MASS | — | `str` |
| `DeltaH_2MASS` | H-band (2MASS system) magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaHerr_2MASS` | uncertainty in DeltaH_2MASS | mag | `float64` |
| `ref_DeltaH_2MASS` | reference for DeltaH_2MASS | — | `str` |
| `DeltaKs_2MASS` | Ks-band (2MASS system) magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaKserr_2MASS` | uncertainty in DeltaKs_2MASS | mag | `float64` |
| `ref_DeltaKs_2MASS` | reference for DeltaKs_2MASS | — | `str` |
| `DeltaF814W` | HST F814W-band magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaF814Werr` | uncertainty in DeltaF814W | mag | `float64` |
| `ref_DeltaF814W` | reference for DeltaF814W | — | `str` |
| `DeltaF850LP` | HST F850LP-band magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaF850LPerr` | uncertainty in DeltaF850LP | mag | `float64` |
| `ref_DeltaF850LP` | reference for DeltaF850LP | — | `str` |
| `DeltaF110W` | HST/NICMOS F110W-band magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaF110Werr` | uncertainty in DeltaF110W | mag | `float64` |
| `ref_DeltaF110W` | reference for DeltaF110W | — | `str` |
| `DeltaF170M` | HST/NICMOS F170M-band magnitude difference of the two components (secondary minus primary) | mag | `float64` |
| `DeltaF170Merr` | uncertainty in DeltaF170M | mag | `float64` |
| `ref_DeltaF170M` | reference for DeltaF170M | — | `str` |
| `spt_pri` | spectral type classification of primary component | — | `str` |
| `spt_sec` | spectral type classification of secondary component | — | `str` |
| `sptnum_pri` | numerical spectral type of primary (M6=6, L0=10, T0=20; negative numbers indicate subdwarfs) | — | `float64` |
| `sptnumerr_pri` | uncertainty in sptnum_pri | — | `float64` |
| `sptnum_sec` | numerical spectral type of secondary (M6=6, L0=10, T0=20; negative numbers indicate subdwarfs) | — | `float64` |
| `sptnumerr_sec` | uncertainty in sptnum_sec | — | `float64` |
| `spt_method_bin` | Reference for resolved spectral type classifications: Opt-direct (directly measured from optical spectra); IR-decomp (derived from IR template spectra; usually constrained by photometry); etc. | — | `str` |
| `ref_spt_bin` | Wavelength range and method used to derive the spectral types spt_pri and  spt_sec. Opt (optical) or IR (near-infrared). Methods: absmag = estimated from spectral type--absolute magnitude relation(s), direct = measurement of a spatially resolved spectrum, decomp = spectral decomposition of an integrated-light spectrum (with or without resolved photometry as additional input), twin = assumption that the component spectral types are identical based on existing resolved photometry. | — | `str` |
| `grav_pri` | surface gravity classification of primary component | — | `str` |
| `grav_sec` | surface gravity classification of secondary component | — | `str` |
| `ref_grav_bin` | Reference for resolved surface gravity classifications | — | `str` |
| `sep_bin` | separation of the binary at epoch_bin, usually the discovery epoch | mas | `float64` |
| `seperr_bin` | uncertainty in sep_bin | mas | `float64` |
| `epoch_bin` | epoch of the quoted separation measurement | UT | `str` |
| `ref_epoch_bin` | Reference for the quoted separation measurement | — | `str` |
| `orbitqual_dlogM` | orbit quality metric: delta(log(Mtot)) = difference between the top and bottom of the 1-sigma interval of the measured a^3/P^2 (i.e., the error in Mtot excluding the uncertainty due to parallax) [colorized by quality level: good, marginal, poor] | dex | `float64` |
| `orbitqual_de` | orbit quality metric: delta(e) = difference between the top and bottom of the 1-sigma interval of the measured eccentricity [colorized by quality level: good, marginal, poor] | — | `float64` |
| `orbitqual_dtobs` | orbit quality metric: Delta(t_obs)/P = fraction of the orbital period that the orbit observations cover (P is the median orbital period) [colorized by quality level: good, marginal, poor] | — | `float64` |
| `orbitqual_status_formula` | final assessment of the orbit quality (good, marginal, or poor) based on the above three metrics and using the same decision tree as in Dupuy & Liu (2017) | — | `str` |
| `ref_orbit_bin` | reference for the orbit fit used to compute the quality metrics | — | `str` |
| `dist_formula` | same dist_formula as in the Main tab, populated using a VLOOKUP() formula | pc | `float64` |
| `disterr_formula` | same disterr_formula as in the Main tab, populated using a VLOOKUP() formula | pc | `float64` |
| `dist_formula_source` | same dist_formula_source as in the Main tab, populated using a VLOOKUP() formula | — | `str` |
| `sepAU_bin_formula` | separation of the binary at epoch_bin (usually the discovery epoch) computed using dist_formula | AU | `float64` |
| `sepAUerr_bin_formula` | uncertainty in sepAU_bin_formula | AU | `float64` |
| `Y_MKO_pri_formula` | Y-band (MKO system) magnitude of the primary component, computed using Y_MKO from the Main tab and DeltaY_MKO in this tab | — | `float64` |
| `Yerr_MKO_pri_formula` | uncertainty in Y_MKO_pri_formula | — | `float64` |
| `Y_MKO_sec_formula` | Y-band (MKO system) magnitude of the secondary component, computed using Y_MKO from the Main tab and DeltaY_MKO in this tab | — | `float64` |
| `Yerr_MKO_sec_formula` | uncertainty in Y_MKO_sec_formula | — | `float64` |
| `ref_Y_MKO_bin_formula` | references for values used in computing resolved Y-band (MKO system) magnitudes | — | `str` |
| `J_MKO_pri_formula` | J-band (MKO system) magnitude of the primary component, computed using J_MKO from the Main tab and DeltaJ_MKO in this tab | — | `float64` |
| `Jerr_MKO_pri_formula` | uncertainty in J_MKO_pri_formula | — | `float64` |
| `J_MKO_sec_formula` | J-band (MKO system) magnitude of the secondary component, computed using J_MKO from the Main tab and DeltaJ_MKO in this tab | — | `float64` |
| `Jerr_MKO_sec_formula` | uncertainty in J_MKO_sec_formula | — | `float64` |
| `ref_J_MKO_bin_formula` | references for values used in computing resolved J-band (MKO system) magnitudes | — | `str` |
| `H_MKO_pri_formula` | H-band (MKO system) magnitude of the primary component, computed using H_MKO from the Main tab and DeltaH_MKO in this tab | — | `float64` |
| `Herr_MKO_pri_formula` | uncertainty in H_MKO_pri_formula | — | `float64` |
| `H_MKO_sec_formula` | H-band (MKO system) magnitude of the secondary component, computed using H_MKO from the Main tab and DeltaH_MKO in this tab | — | `float64` |
| `Herr_MKO_sec_formula` | uncertainty in H_MKO_sec_formula | — | `float64` |
| `ref_H_MKO_bin_formula` | references for values used in computing resolved H-band (MKO system) magnitudes | — | `str` |
| `K_MKO_pri_formula` | K-band (MKO system) magnitude of the primary component, computed using K_MKO from the Main tab and DeltaK_MKO in this tab | — | `float64` |
| `Kerr_MKO_pri_formula` | uncertainty in K_MKO_pri_formula | — | `float64` |
| `K_MKO_sec_formula` | K-band (MKO system) magnitude of the secondary component, computed using K_MKO from the Main tab and DeltaK_MKO in this tab | — | `float64` |
| `Kerr_MKO_sec_formula` | uncertainty in K_MKO_sec_formula | — | `float64` |
| `ref_K_MKO_bin_formula` | references for values used in computing resolved K-band (MKO system) magnitudes | — | `str` |
| `J_2MASS_pri_formula` | J-band (2MASS system) magnitude of the primary component, computed using J_2MASS from the Main tab and DeltaJ_2MASS in this tab | — | `float64` |
| `Jerr_2MASS_pri_formula` | uncertainty in J_2MASS_pri_formula | — | `float64` |
| `J_2MASS_sec_formula` | J-band (2MASS system) magnitude of the secondary component, computed using J_2MASS from the Main tab and DeltaJ_2MASS in this tab | — | `float64` |
| `Jerr_2MASS_sec_formula` | uncertainty in J_2MASS_sec_formula | — | `float64` |
| `ref_J_2MASS_bin_formula` | references for values used in computing resolved J-band (2MASS system) magnitudes | — | `str` |
| `H_2MASS_pri_formula` | H-band (2MASS system) magnitude of the primary component, computed using H_2MASS from the Main tab and DeltaH_2MASS in this tab | — | `float64` |
| `Herr_2MASS_pri_formula` | uncertainty in H_2MASS_pri_formula | — | `float64` |
| `H_2MASS_sec_formula` | H-band (2MASS system) magnitude of the secondary component, computed using H_2MASS from the Main tab and DeltaH_2MASS in this tab | — | `float64` |
| `Herr_2MASS_sec_formula` | uncertainty in H_2MASS_sec_formula | — | `float64` |
| `ref_H_2MASS_bin_formula` | references for values used in computing resolved H-band (2MASS system) magnitudes | — | `str` |
| `Ks_2MASS_pri_formula` | Ks-band (2MASS system) magnitude of the primary component, computed using Ks_2MASS from the Main tab and DeltaKs_2MASS in this tab | — | `float64` |
| `Kserr_2MASS_pri_formula` | uncertainty in Ks_2MASS_pri_formula | — | `float64` |
| `Ks_2MASS_sec_formula` | Ks-band (2MASS system) magnitude of the secondary component, computed using Ks_2MASS from the Main tab and DeltaKs_2MASS in this tab | — | `float64` |
| `Kserr_2MASS_sec_formula` | uncertainty in Ks_2MASS_sec_formula | — | `float64` |
| `ref_Ks_2MASS_bin_formula` | references for values used in computing resolved Ks-band (2MASS system) magnitudes | — | `str` |

## Notes

- Source: raw-data/UltracoolSheet - Binaries.csv
- Descriptions and units enriched from raw-data/UltracoolSheet - README.csv (tab: Binaries).
- UltracoolSheet sentinel handling: `null` and `NaN` treated as missing (pandas NA).
- String columns display as `str` (pandas object dtype).
- 34 numeric column(s) with no units in README (likely dimensionless flags/counts): `sptnum_pri`, `sptnumerr_pri`, `sptnum_sec`, `sptnumerr_sec`, `orbitqual_de`, `orbitqual_dtobs`, `Y_MKO_pri_formula`, `Yerr_MKO_pri_formula`, `Y_MKO_sec_formula`, `Yerr_MKO_sec_formula`, `J_MKO_pri_formula`, `Jerr_MKO_pri_formula`, `J_MKO_sec_formula`, `Jerr_MKO_sec_formula`, `H_MKO_pri_formula` ....
