# Column Information: UltracoolSheet - FundamentalProperties.csv

**File:** `UltracoolSheet - FundamentalProperties.csv`
**Format:** csv
**Reader:** pandas
**Rows:** 1054
**Columns:** 114

| Column | Description | Units | Type |
|--------|-------------|-------|------|
| `name` | unique object name that is identical to the one used in Main tab (from Triples+ tab description) | — | `str` |
| `name_simbadable` | SIMBAD-able name (which is true for most values in the name field, but not all) (from Main tab description) | — | `str` |
| `ref_discovery` | Reference code for discovery | — | `str` |
| `flag` | Literature flag(s) for the target, semicolon-delimited (see literature_flag in Main tab for the tag inventory). | — | `str` |
| `ref_flag` | Reference code for flag | — | `str` |
| `age_category` | Category assigned to the object regarding its age estimate, based on the approach described in Sanghi et al. (2023, ApJ, in press).   In brief: * BANYAN Sigma is used with the UCS astrometry to assess moving group membership. Objects with >=90% membership probability are assigned to the group, with the string used in BANYAN Sigma (BPMG = beta Pic moving group, etc.) and a "!" appended to the string if full 6-d kinematic information is available (parallax, proper motion & RV). Objects with membership probability of 80-90% are assigned to the group, with a "?" appended, which is also appended for objects whose >=90% memberships rely on photometric distances or whose spectroscopic gravities are in conflict with such membership (FLD-G objects in <100 Myr moving groups). * Objects with field membership assigned by BANYAN Sigma but with low-gravity spectra are assigned to the age category corresponding to their gravity classification.    * If there is an age estimate for the object on the basis of it belonging to the stellar multiple (i.e. it's a companion to a higher mass star or in a binary system), then the name of the object is given here.  For these cases, we also list SFR/YMG information if relevant, so that this information is tracked (e.g. age_category can be used to select all objects in specific SFR/YMG), which such information separated by a semi-colon.    (For such semi-colon delimited entries, it's the first item in the list that is adopted as the age.) * If there is ancillary age information in the literature in the flag column, this is considered as well, which can lead to the outcome which is in accord with the BANYAN Sigma information or in discord (which can lead to a "?" designation or not, based on a judgment call - see age_category_justification text below for more details). * Finally, all the strings in this column (ignoring the ? and ! suffixes) correspond to entries in the AgeValues tab, which gives the associated ages, uncertainties & references. (from Main tab description) | — | `str` |
| `age_category_justification` | Justification for the assigned age_category value.   * "UCS+BANYAN" means assignment based on our BANYAN Sigma calculations using the UltracoolSheet astrometry.   (For objects that are placed in YMGs using old-objects photometric distances but whose memberships are not upheld using young-object photometric distances, these are assigned field membership and flagged with "UCS_24(dphot)" to highlight the inconsistency in the photometric distances.) * Citations are provided for objects with other memberships or spectroscopic gravities.    * "system_age" is listed for objects with individual age determinations (which are tabulated & cited in the AgeValues tab).    * "UCS_24" means we needed to make a judgment call to reconcile multiple pieces of info (or no info at all).   * Note that for objects in star-forming regions (esp. USCO), we often defer to the literature membership even when not fully supported by the BANYAN Sigma results, since we did not do a complete examination of the literature associated with objects in these regions.  A more careful look at membership for these objects is warranted, beyond our large-scale analysis here. (from Main tab description) | — | `str` |
| `ra_j2000_formula` | same ra_j2000_formula as in the Main tab, populated using a VLOOKUP() formula (from Triples+ tab description) | deg | `float64` |
| `dec_j2000_formula` | same dec_j2000_formula as in the Main tab, populated using a VLOOKUP() formula (from Triples+ tab description) | deg | `float64` |
| `source_j2000_formula` | same source_j2000_formula as in the Main tab, populated using a VLOOKUP() formula (from Triples+ tab description) | — | `str` |
| `designation_P1_formula` | Pan-STARRS1 3π Survey DR2 designation, auto-generated from the PS1 DR2 coordinates. (Some objects with a designation were detected by Pan-STARRS1 but the photometry is of insufficient quality to appear in this table; see Best et al. 2018). (from Main tab description) | — | `str` |
| `g_P1` | g-band photometry from Pan-STARRS1 (from Main tab description) | mag | `float64` |
| `gerr_P1` | Uncertainty in g-band photometry from Pan-STARRS1. A value of -999 denotes robust PS1 detection for a companion but contaminated/unreliable photometry due to the brighter host star. (from Main tab description) | mag | `float64` |
| `ref_g_P1` | Reference code for g_P1 | — | `str` |
| `r_P1` | r-band photometry from Pan-STARRS1 (from Main tab description) | mag | `float64` |
| `rerr_P1` | Uncertainty in r-band photometry from Pan-STARRS1. A value of -999 denotes robust PS1 detection for a companion but contaminated/unreliable photometry due to the brighter host star. (from Main tab description) | mag | `float64` |
| `ref_r_P1` | Reference code for r_P1 | — | `str` |
| `i_P1` | i-band photometry from Pan-STARRS1 (from Main tab description) | mag | `float64` |
| `ierr_P1` | Uncertainty in i-band photometry from Pan-STARRS1. A value of -999 denotes robust PS1 detection for a companion but contaminated/unreliable photometry due to the brighter host star. (from Main tab description) | mag | `float64` |
| `ref_i_P1` | Reference code for i_P1 | — | `str` |
| `z_P1` | z-band photometry from Pan-STARRS1 (from Main tab description) | mag | `float64` |
| `zerr_P1` | Uncertainty in z-band photometry from Pan-STARRS1. A value of -999 denotes robust PS1 detection for a companion but contaminated/unreliable photometry due to the brighter host star. (from Main tab description) | mag | `float64` |
| `ref_z_P1` | Reference code for z_P1 | — | `str` |
| `y_P1` | y-band photometry from Pan-STARRS1 (from Main tab description) | mag | `float64` |
| `yerr_P1` | Uncertainty in y-band photometry from Pan-STARRS1. A value of -999 denotes robust PS1 detection for a companion but contaminated/unreliable photometry due to the brighter host star. (from Main tab description) | mag | `float64` |
| `ref_y_P1` | Reference code for y_P1 | — | `str` |
| `designation_2mass` | 2MASS designation (from Main tab description) | — | `str` |
| `BP_Gaia` | BP-band photometry from Gaia for the Object itself (if available) (from Main tab description) | mag | `float64` |
| `BPerr_Gaia` | Uncertainty in BP_Gaia (from Main tab description) | mag | `float64` |
| `G_Gaia` | G-band photometry from Gaia for the Object itself (if available) (from Main tab description) | mag | `float64` |
| `Gerr_Gaia` | Uncertainty in G_Gaia (from Main tab description) | mag | `float64` |
| `RP_Gaia` | RP-band photometry from Gaia for the Object itself (if available) (from Main tab description) | mag | `float64` |
| `RPerr_Gaia` | Uncertainty in RP_Gaia (from Main tab description) | mag | `float64` |
| `ref_photom_Gaia` | Reference code for photom_Gaia | — | `str` |
| `J_2MASS` | J-band photometry from 2MASS (from Main tab description) | mag | `float64` |
| `Jerr_2MASS` | Uncertainty in J-band photometry from 2MASS. NaN indicates that J_2MASS is an upper limit. (from Main tab description) | mag | `float64` |
| `ref_J_2MASS` | Reference code for J_2MASS | — | `str` |
| `H_2MASS` | H-band photometry from 2MASS (from Main tab description) | mag | `float64` |
| `Herr_2MASS` | Uncertainty in H-band photometry from 2MASS. NaN indicates that H_2MASS is an upper limit. (from Main tab description) | mag | `float64` |
| `ref_H_2MASS` | Reference code for H_2MASS | — | `str` |
| `Ks_2MASS` | Ks-band photometry from 2MASS. Contains a handful of Ks magnitudes from instruments other than the 2MASS cameras. (from Main tab description) | mag | `float64` |
| `Kserr_2MASS` | Uncertainty in Ks-band photometry from 2MASS. NaN indicates that Ks_2MASS is an upper limit. Contains a handful of Ks magnitude uncertainties from instruments other than the 2MASS cameras. (from Main tab description) | mag | `float64` |
| `ref_Ks_2MASS` | Reference code for Ks_2MASS | — | `str` |
| `designation_ukidss` | UKIDSS survey designation. | — | `str` |
| `J_ukidss` | J-band photometry from UKIDSS. | mag | `float64` |
| `Jerr_ukidss` | Uncertainty in UKIDSS J-band photometry. | mag | `float64` |
| `H_ukidss` | H-band photometry from UKIDSS. | mag | `float64` |
| `Herr_ukidss` | Uncertainty in UKIDSS H-band photometry. | mag | `float64` |
| `K_ukidss` | K-band photometry from UKIDSS. | mag | `float64` |
| `Kerr_ukidss` | Uncertainty in UKIDSS K-band photometry. | mag | `float64` |
| `J_MKO` | J-band photometry in MKO system (from Main tab description) | mag | `float64` |
| `Jerr_MKO` | Uncertainty in J-band photometry in MKO system. NaN indicates that J_MKO is an upper limit. (from Main tab description) | mag | `float64` |
| `ref_J_MKO` | Reference code for J_MKO | — | `str` |
| `H_MKO` | H-band photometry in MKO system (from Main tab description) | mag | `float64` |
| `Herr_MKO` | Uncertainty in H-band photometry in MKO system. NaN indicates that H_MKO is an upper limit. (from Main tab description) | mag | `float64` |
| `ref_H_MKO` | Reference code for H_MKO | — | `str` |
| `K_MKO` | K-band photometry in MKO system (from Main tab description) | mag | `float64` |
| `Kerr_MKO` | Uncertainty in K-band photometry in MKO system. NaN indicates that K_MKO is an upper limit. (from Main tab description) | mag | `float64` |
| `ref_K_MKO` | Reference code for K_MKO | — | `str` |
| `designation_WISE` | CatWISE2020 designation if available, else AllWISE designation (from Main tab description) | — | `str` |
| `W1` | W1-band photometry from CatWISE (w1mpro) if available, else AllWISE (from Main tab description) | mag | `float64` |
| `W1err` | Uncertainty in W1-band photometry. NaN indicates that W1 is an upper limit. (from Main tab description) | mag | `float64` |
| `ref_W1` | Reference code for W1 | — | `str` |
| `W2` | W2-band photometry from CatWISE (w2mpro) if available, else AllWISE (from Main tab description) | mag | `float64` |
| `W2err` | Uncertainty in W2-band photometry. NaN indicates that W2 is an upper limit. (from Main tab description) | mag | `float64` |
| `ref_W2` | Reference code for W2 | — | `str` |
| `W3` | W3-band photometry from AllWISE (from Main tab description) | mag | `float64` |
| `W3err` | Uncertainty in W3-band photometry. NaN indicates that W3 is an upper limit. (from Main tab description) | mag | `float64` |
| `ref_W3` | Reference code for W3 | — | `str` |
| `W4` | W4-band photometry from AllWISE (from Main tab description) | mag | `float64` |
| `W4err` | Uncertainty in W4-band photometry. NaN indicates that W4 is an upper limit. (from Main tab description) | mag | `float64` |
| `ref_W4` | Reference code for W4 | — | `str` |
| `ch1` | Spitzer [3.6]-band photometry (from Main tab description) | mag | `float64` |
| `ch1err` | Uncertainty in Spitzer [3.6]-band photometry (from Main tab description) | mag | `float64` |
| `ch2` | Spitzer [4.5]-band photometry (from Main tab description) | mag | `float64` |
| `ch2err` | Uncertainty in Spitzer [4.5]-band photometry (from Main tab description) | mag | `float64` |
| `ref_Spitzer` | Reference code for Spitzer | — | `str` |
| `plx_formula` | Final adopted parallax; preference order is plx_DR3/DR2, then the most precise of [plx_lit, plx_UKIRT, plx_P1], excluding plx_P1 measurements with plx_P1/eplx_P1 < 5 (from Main tab description) | mas | `float64` |
| `plxerr_formula` | Uncertainty in plx_formula (from Main tab description) | mas | `float64` |
| `ref_plx_formula` | Reference code for plx_formula | — | `str` |
| `grav_opt` | Optical gravity classification: beta, gamma, delta for increasingly low gravity (from Main tab description) | — | `str` |
| `ref_grav_opt` | Reference code for grav_opt | — | `str` |
| `grav_ir` | NIR gravity classification: FLD-G, INT-G, VL-G; or beta, gamma, delta (from Main tab description) | — | `str` |
| `ref_grav_ir` | Reference code for grav_ir | — | `str` |
| `spt_opt` | Optical spectral type classification (uncertainties are assumed to be 0.5 subtypes, an appended ":" implies an uncertainty of 1 subtype, and an appended "::" implies an uncertainty of 2 subtype) (from Main tab description) | — | `str` |
| `ref_spt_opt` | Reference code for spt_opt | — | `str` |
| `spt_ir` | NIR spectral type classification (uncertainties are assumed to be 0.5 subtypes, an appended ":" implies an uncertainty of 1 subtype, and an appended "::" implies an uncertainty of 2 subtype) (from Main tab description) | — | `str` |
| `ref_spt_ir` | Reference code for spt_ir | — | `str` |
| `sptnum_opt_formula` | Numerical optical spectral type (M6=6, L0=10, T0=20; negative numbers indicate subdwarfs) (from Main tab description) | — | `float64` |
| `sptnum_ir_formula` | Numerical NIR spectral type (M6=6, L0=10, T0=20; negative numbers indicate subdwarfs) (from Main tab description) | — | `float64` |
| `sptnum_formula` | Adopted numerical spectral type (when both optical and NIR types are available, chooses optical types for M and L dwarfs and NIR types for T dwarfs) (from Main tab description) | — | `float64` |
| `dist_formula` | same dist_formula as in the Main tab, populated using a VLOOKUP() formula (from Triples+ tab description) | pc | `float64` |
| `disterr_formula` | same disterr_formula as in the Main tab, populated using a VLOOKUP() formula (from Triples+ tab description) | pc | `float64` |
| `dist_formula_source` | same dist_formula_source as in the Main tab, populated using a VLOOKUP() formula (from Triples+ tab description) | — | `str` |
| `spex_slit_size` | IRTF/SpeX slit size used to collect the object's SpeX Prism spectra | arcsec | `float64` |
| `spex_prism_snr` | Median signal-to-noise ratio (S/N) of the SpeX Prism spectrum for the standard IR bandpasses and also for two wavelength regions free of methane absorption (H_blue = 1.49–1.63 microns and K_blue = 2.03–2.20 microns), which are relevant for T-dwarf spectra. The S/N are presented in the following order: Y, J, H, H_blue, K, K_blue | — | `str` |
| `spex_prism_ref` | Reference for the object's SpeX Prism spectrum | — | `str` |
| `best_fit_atmo_model_name` | Atmospheric model that best fits an object's optical to mid-infrared spectral energy distribution. (See Section 4 of Sanghi et al. 2023). | — | `str` |
| `reduced_chi2_best_fit` | Reduced chi-square for the best-fit atmospheric model spectrum to an objects optical to mid-infrared spectral energy distribution. | — | `float64` |
| `teff_atmo` | Atmospheric model-derived effective temperature | K | `int64` |
| `radius_atmo` | Atmospheric model-derived radius | Rjup | `float64` |
| `logg_atmo` | Atmospheric model-derived surface gravity | dex | `float64` |
| `log_lbol_lsun` | Bolometric luminosity | dex | `float64` |
| `log_lbol_lsun_err` | Uncertainty in bolometric luminosity | dex | `float64` |
| `lbol_flag` | TRUE for objects with reduced_chi2_best_fit > 50. (See Section 5.2 of Sanghi et al. 2023). | bool | `bool` |
| `evo_model_name` | Evolutionary model used to estimate fundamental parameters using Bayesian rejection sampling. (See Section 7 of Sanghi et al. 2023) | — | `str` |
| `teff_evo` | Evolutionary model-derived effective temperature | K | `int64` |
| `teff_evo_err` | Uncertainty in the evolutionary model-derived effective temperature | K | `int64` |
| `radius_evo` | Evolutionary model-derived radius | Rjup | `float64` |
| `radius_evo_err` | Uncertainty in the evolutionary model-derived radius | Rjup | `float64` |
| `mass_evo` | Evolutionary model-derived mass | Mjup | `float64` |
| `mass_evo_err` | Uncertainty in the evolutionary model-derived mass | Mjup | `float64` |
| `logg_evo` | Evolutionary model-derived surface gravity | dex | `float64` |
| `logg_evo_err` | Uncertainty in the evolutionary model-derived surface gravity | dex | `float64` |

## Notes

- Source: raw-data/UltracoolSheet - FundamentalProperties.csv
- Descriptions and units enriched from raw-data/UltracoolSheet - README.csv (tab: FundamentalProperties).
- UltracoolSheet sentinel handling: `null` and `NaN` treated as missing (pandas NA).
- String columns display as `str` (pandas object dtype).
- 4 numeric column(s) with no units in README (likely dimensionless flags/counts): `sptnum_opt_formula`, `sptnum_ir_formula`, `sptnum_formula`, `reduced_chi2_best_fit`.
