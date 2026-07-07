## Schema Mapping Validation Report
Source: raw-data/ → schema.yaml
Date: 2026-07-07

### Per-tab counts

| Tab | Null violations | Type mismatches | Clean | Skipped |
|---|---:|---:|---:|---:|
| Main | 82 | 18 | 200 | 23 |
| Binaries | 23 | 2 | 84 | 18 |
| Triples+ | 18 | 6 | 128 | 28 |
| FundamentalProperties | 0 | 1 | 16 | 97 |
| AgeValues | 0 | 0 | 0 | 0 |
| References | 0 | 0 | 6 | 0 |

### Nullable Violations  (123 issues)

| Tab | Data Column | Maps To | Null Count | Total Rows | % Null |
|---|---|---|---:|---:|---:|
| Main | `name_simbadable` | Names.other_name | 62 | 3890 | 1.6% |
| Main | `literature_flag` | SourceTypes.source_type | 2858 | 3890 | 73.5% |
| Main | `ref_literature_flag` | SourceTypes.reference | 2854 | 3890 | 73.4% |
| Main | `designation_P1_formula` | Names.other_name | 914 | 3890 | 23.5% |
| Main | `ref_radec_P1` | Positions.reference | 914 | 3890 | 23.5% |
| Main | `ref_g_P1` | Photometry.reference | 3418 | 3890 | 87.9% |
| Main | `ref_r_P1` | Photometry.reference | 2756 | 3890 | 70.8% |
| Main | `ref_i_P1` | Photometry.reference | 1726 | 3890 | 44.4% |
| Main | `ref_z_P1` | Photometry.reference | 1267 | 3890 | 32.6% |
| Main | `ref_y_P1` | Photometry.reference | 1128 | 3890 | 29.0% |
| Main | `ref_photom_Gaia` | Photometry.reference | 1959 | 3890 | 50.4% |
| Main | `designation_2mass` | Names.other_name | 1058 | 3890 | 27.2% |
| Main | `ref_J_2MASS` | Photometry.reference | 893 | 3890 | 23.0% |
| Main | `ref_H_2MASS` | Photometry.reference | 906 | 3890 | 23.3% |
| Main | `ref_Ks_2MASS` | Photometry.reference | 813 | 3890 | 20.9% |
| Main | `designation_MKO` | Names.other_name | 2606 | 3890 | 67.0% |
| Main | `ref_Y_MKO` | Photometry.reference | 1737 | 3890 | 44.7% |
| Main | `ref_J_MKO` | Photometry.reference | 765 | 3890 | 19.7% |
| Main | `ref_H_MKO` | Photometry.reference | 1546 | 3890 | 39.7% |
| Main | `ref_K_MKO` | Photometry.reference | 1344 | 3890 | 34.6% |
| Main | `ref_Lp_MKO` | Photometry.reference | 3772 | 3890 | 97.0% |
| Main | `ref_Mp_MKO` | Photometry.reference | 3839 | 3890 | 98.7% |
| Main | `designation_WISE` | Names.other_name | 181 | 3890 | 4.7% |
| Main | `ref_astrom_WISE` | Positions.reference | 181 | 3890 | 4.7% |
| Main | `ref_W1` | Photometry.reference | 179 | 3890 | 4.6% |
| Main | `ref_W2` | Photometry.reference | 176 | 3890 | 4.5% |
| Main | `ref_W3` | Photometry.reference | 396 | 3890 | 10.2% |
| Main | `ref_W4` | Photometry.reference | 396 | 3890 | 10.2% |
| Main | `ref_Spitzer` | Photometry.reference | 3105 | 3890 | 79.8% |
| Main | `plx_formula` | Parallaxes.parallax_mas | 1457 | 3890 | 37.5% |
| Main | `ref_plx_formula` | Parallaxes.reference | 1457 | 3890 | 37.5% |
| Main | `pmra_formula` | ProperMotions.pm_ra | 14 | 3890 | 0.4% |
| Main | `pmdec_formula` | ProperMotions.pm_dec | 14 | 3890 | 0.4% |
| Main | `ref_pm_formula` | ProperMotions.reference | 14 | 3890 | 0.4% |
| Main | `rv_formula` | RadialVelocities.rv_kms | 3019 | 3890 | 77.6% |
| Main | `ref_rv_formula` | RadialVelocities.reference | 3019 | 3890 | 77.6% |
| Main | `plx_lit` | Parallaxes.parallax_mas | 2782 | 3890 | 71.5% |
| Main | `ref_plx_lit` | Parallaxes.reference | 2782 | 3890 | 71.5% |
| Main | `pmra_lit` | ProperMotions.pm_ra | 727 | 3890 | 18.7% |
| Main | `pmdec_lit` | ProperMotions.pm_dec | 727 | 3890 | 18.7% |
| Main | `ref_pm_lit` | ProperMotions.reference | 724 | 3890 | 18.6% |
| Main | `rv_lit` | RadialVelocities.rv_kms | 2629 | 3890 | 67.6% |
| Main | `ref_rv_lit` | RadialVelocities.reference | 2629 | 3890 | 67.6% |
| Main | `plx_UKIRT` | Parallaxes.parallax_mas | 3542 | 3890 | 91.1% |
| Main | `pmra_UKIRT` | ProperMotions.pm_ra | 3542 | 3890 | 91.1% |
| Main | `pmdec_UKIRT` | ProperMotions.pm_dec | 3542 | 3890 | 91.1% |
| Main | `ref_plx_UKIRT` | Parallaxes.reference | 3542 | 3890 | 91.1% |
| Main | `astrom_Gaia` | Positions.reference | 1809 | 3890 | 46.5% |
| Main | `plx_Gaia` | Parallaxes.parallax_mas | 2094 | 3890 | 53.8% |
| Main | `pmra_Gaia` | ProperMotions.pm_ra | 2094 | 3890 | 53.8% |
| Main | `pmdec_Gaia` | ProperMotions.pm_dec | 2094 | 3890 | 53.8% |
| Main | `rv_Gaia` | RadialVelocities.rv_kms | 3740 | 3890 | 96.1% |
| Main | `sourceID_Gaia_DR3` | Names.other_name | 1813 | 3890 | 46.6% |
| Main | `sourceID_Gaia_DR2` | Names.other_name | 1850 | 3890 | 47.6% |
| Main | `pmra_P1` | ProperMotions.pm_ra | 1341 | 3890 | 34.5% |
| Main | `pmdec_P1` | ProperMotions.pm_dec | 1341 | 3890 | 34.5% |
| Main | `ref_pm_P1` | ProperMotions.reference | 1341 | 3890 | 34.5% |
| Main | `pmra_catwise` | ProperMotions.pm_ra | 249 | 3890 | 6.4% |
| Main | `pmdec_catwise` | ProperMotions.pm_dec | 249 | 3890 | 6.4% |
| Main | `grav_opt` | SourceTypes.source_type | 3797 | 3890 | 97.6% |
| Main | `ref_grav_opt` | SourceTypes.reference | 3797 | 3890 | 97.6% |
| Main | `grav_ir` | SourceTypes.source_type | 3250 | 3890 | 83.5% |
| Main | `ref_grav_ir` | SourceTypes.reference | 3250 | 3890 | 83.5% |
| Main | `spt_opt` | SourceTypes.source_type | 2104 | 3890 | 54.1% |
| Main | `ref_spt_opt` | SourceTypes.reference | 2104 | 3890 | 54.1% |
| Main | `spt_ir` | SourceTypes.source_type | 1058 | 3890 | 27.2% |
| Main | `ref_spt_ir` | SourceTypes.reference | 1058 | 3890 | 27.2% |
| Main | `sptnum_opt_formula` | SourceTypes.source_type | 2107 | 3890 | 54.2% |
| Main | `sptnum_ir_formula` | SourceTypes.source_type | 1062 | 3890 | 27.3% |
| Main | `name_simbad` | Names.other_name | 63 | 3890 | 1.6% |
| Main | `ref_radec_j2000_simbad` | Positions.reference | 103 | 3890 | 2.6% |
| Main | `pmra_simbad` | ProperMotions.pm_ra | 1038 | 3890 | 26.7% |
| Main | `pmdec_simbad` | ProperMotions.pm_dec | 1038 | 3890 | 26.7% |
| Main | `ref_pm_simbad` | ProperMotions.reference | 1038 | 3890 | 26.7% |
| Main | `plx_simbad` | Parallaxes.parallax_mas | 1728 | 3890 | 44.4% |
| Main | `ref_plx_simbad` | Parallaxes.reference | 1727 | 3890 | 44.4% |
| Main | `identifiers_simbad` | Names.other_name | 63 | 3890 | 1.6% |
| Main | `pmra_P1_PV34` | ProperMotions.pm_ra | 1390 | 3890 | 35.7% |
| Main | `pmdec_P1_PV34` | ProperMotions.pm_dec | 1390 | 3890 | 35.7% |
| Main | `ref_pm_P1_PV34` | ProperMotions.reference | 1390 | 3890 | 35.7% |
| Main | `name_simpleDB` | Names.other_name | 811 | 3890 | 20.8% |
| Main | `gucds_shortname` | Names.other_name | 591 | 3890 | 15.2% |
| Binaries | `ref_DeltaY_MKO` | CompanionParameters.reference | 162 | 177 | 91.5% |
| Binaries | `ref_DeltaJ_MKO` | CompanionParameters.reference | 88 | 177 | 49.7% |
| Binaries | `ref_DeltaH_MKO` | CompanionParameters.reference | 88 | 177 | 49.7% |
| Binaries | `ref_DeltaK_MKO` | CompanionParameters.reference | 91 | 177 | 51.4% |
| Binaries | `ref_DeltaLp_MKO` | CompanionParameters.reference | 157 | 177 | 88.7% |
| Binaries | `ref_DeltaJ_2MASS` | CompanionParameters.reference | 128 | 177 | 72.3% |
| Binaries | `ref_DeltaH_2MASS` | CompanionParameters.reference | 128 | 177 | 72.3% |
| Binaries | `ref_DeltaKs_2MASS` | CompanionParameters.reference | 97 | 177 | 54.8% |
| Binaries | `ref_DeltaF814W` | CompanionParameters.reference | 143 | 177 | 80.8% |
| Binaries | `ref_DeltaF850LP` | CompanionParameters.reference | 161 | 177 | 91.0% |
| Binaries | `ref_DeltaF110W` | CompanionParameters.reference | 155 | 177 | 87.6% |
| Binaries | `ref_DeltaF170M` | CompanionParameters.reference | 154 | 177 | 87.0% |
| Binaries | `ref_spt_bin` | CompanionParameters.reference | 84 | 177 | 47.5% |
| Binaries | `ref_grav_bin` | CompanionParameters.reference | 164 | 177 | 92.7% |
| Binaries | `ref_epoch_bin` | CompanionRelationships.reference | 32 | 177 | 18.1% |
| Binaries | `ref_orbit_bin` | CompanionParameters.reference | 111 | 177 | 62.7% |
| Binaries | `ref_Y_MKO_bin_formula` | CompanionParameters.reference | 164 | 177 | 92.7% |
| Binaries | `ref_J_MKO_bin_formula` | CompanionParameters.reference | 101 | 177 | 57.1% |
| Binaries | `ref_H_MKO_bin_formula` | CompanionParameters.reference | 106 | 177 | 59.9% |
| Binaries | `ref_K_MKO_bin_formula` | CompanionParameters.reference | 102 | 177 | 57.6% |
| Binaries | `ref_J_2MASS_bin_formula` | CompanionParameters.reference | 129 | 177 | 72.9% |
| Binaries | `ref_H_2MASS_bin_formula` | CompanionParameters.reference | 130 | 177 | 73.4% |
| Binaries | `ref_Ks_2MASS_bin_formula` | CompanionParameters.reference | 101 | 177 | 57.1% |
| Triples+ | `ref_DeltaJ_MKO_TripQuad` | CompanionParameters.reference | 1 | 5 | 20.0% |
| Triples+ | `ref_DeltaH_MKO_TripQuad` | CompanionParameters.reference | 1 | 5 | 20.0% |
| Triples+ | `ref_DeltaK_MKO_TripQuad` | CompanionParameters.reference | 2 | 5 | 40.0% |
| Triples+ | `ref_DeltaLp_MKO_TripQuad` | CompanionParameters.reference | 3 | 5 | 60.0% |
| Triples+ | `ref_DeltaJ_2MASS_TripQuad` | CompanionParameters.reference | 2 | 5 | 40.0% |
| Triples+ | `ref_DeltaH_2MASS_TripQuad` | CompanionParameters.reference | 2 | 5 | 40.0% |
| Triples+ | `ref_DeltaKs_2MASS_TripQuad` | CompanionParameters.reference | 1 | 5 | 20.0% |
| Triples+ | `ref_DeltaF814W_TripQuad` | CompanionParameters.reference | 2 | 5 | 40.0% |
| Triples+ | `ref_DeltaF850LP_TripQuad` | CompanionParameters.reference | 4 | 5 | 80.0% |
| Triples+ | `ref_DeltaF110W_TripQuad` | CompanionParameters.reference | 4 | 5 | 80.0% |
| Triples+ | `ref_DeltaF170M_TripQuad` | CompanionParameters.reference | 4 | 5 | 80.0% |
| Triples+ | `ref_grav_TripQuad` | CompanionParameters.reference | 5 | 5 | 100.0% |
| Triples+ | `ref_orbit_TripQuad_21` | CompanionParameters.reference | 2 | 5 | 40.0% |
| Triples+ | `ref_orbit_TripQuad_32` | CompanionParameters.reference | 4 | 5 | 80.0% |
| Triples+ | `ref_J_MKO_1_formula` | CompanionParameters.reference | 3 | 5 | 60.0% |
| Triples+ | `ref_K_MKO_1_formula` | CompanionParameters.reference | 5 | 5 | 100.0% |
| Triples+ | `ref_J_2MASS_1_formula` | CompanionParameters.reference | 5 | 5 | 100.0% |
| Triples+ | `ref_Ks_2MASS_1_formula` | CompanionParameters.reference | 3 | 5 | 60.0% |

### Type Mismatches  (27 issues)

| Tab | Data Column | Data Type | Maps To | Expected Type |
|---|---|---|---|---|
| Main | `age_distribution_gyr_formula` | `str` | ModeledParameters.error_upper | `double` |
| Main | `g_nphot_P1` | `float64` | Photometry.comments | `string` |
| Main | `r_nphot_P1` | `float64` | Photometry.comments | `string` |
| Main | `i_nphot_P1` | `float64` | Photometry.comments | `string` |
| Main | `z_nphot_P1` | `float64` | Photometry.comments | `string` |
| Main | `y_nphot_P1` | `float64` | Photometry.comments | `string` |
| Main | `epoch_2mass` | `str` | Positions.epoch_year | `double` |
| Main | `chi2_W1` | `float64` | Photometry.comments | `string` |
| Main | `chi2_W2` | `float64` | Photometry.comments | `string` |
| Main | `chi2_W3` | `float64` | Photometry.comments | `string` |
| Main | `chi2_W4` | `float64` | Photometry.comments | `string` |
| Main | `nb_AllWISE` | `float64` | Photometry.comments | `string` |
| Main | `neigh_AllWISE` | `float64` | Photometry.comments | `string` |
| Main | `sourceID_Gaia_DR3` | `float64` | Names.other_name | `string` |
| Main | `sourceID_Gaia_DR2` | `float64` | Names.other_name | `string` |
| Main | `sptnum_opt_formula` | `float64` | SourceTypes.source_type | `string` |
| Main | `sptnum_ir_formula` | `float64` | SourceTypes.source_type | `string` |
| Main | `sptnum_formula` | `float64` | SourceTypes.adopted | `boolean` |
| Binaries | `spt_pri` | `str` | CompanionParameters.value | `double` |
| Binaries | `spt_sec` | `str` | CompanionParameters.value | `double` |
| Triples+ | `spt_1` | `str` | CompanionParameters.value | `double` |
| Triples+ | `spt_2` | `str` | CompanionParameters.value | `double` |
| Triples+ | `spt_3` | `str` | CompanionParameters.value | `double` |
| Triples+ | `ref_grav_TripQuad` | `float64` | CompanionParameters.reference | `string` |
| Triples+ | `ref_K_MKO_1_formula` | `float64` | CompanionParameters.reference | `string` |
| Triples+ | `ref_J_2MASS_1_formula` | `float64` | CompanionParameters.reference | `string` |
| FundamentalProperties | `lbol_flag` | `bool` | ModeledParameters.comments | `string` |

### Schema fields not found (10)

Fields mapped to tables/columns absent from the current `schema.yaml`. These will be added by `astrodb-build-schema-generate`.

| Tab | Input Column | Missing Field |
|---|---|---|
| Main | `dist_formula` | `ModeledParameters.adopted=True` |
| AgeValues | `age_category_name` | `AgeCategoryList.age_category_name` |
| AgeValues | `age_type` | `AgeCategoryList.age_type` |
| AgeValues | `age_gyr` | `AgeCategoryList.age_gyr` |
| AgeValues | `age_upp_err` | `AgeCategoryList.age_upp_err` |
| AgeValues | `age_low_err` | `AgeCategoryList.age_low_err` |
| AgeValues | `age_range_type` | `AgeCategoryList.age_range_type` |
| AgeValues | `ref_age` | `AgeCategoryList.reference` |
| AgeValues | `age_notes` | `AgeCategoryList.notes` |
| AgeValues | `age_not_used` | `AgeCategoryList.not_used` |

### Clean Mappings  (434 columns OK)

See per-tab schema-match artifacts for the full listing (this section is summarized to keep the report compact).

### Summary
- **123** nullable violations
- **27** type mismatches
- **0** data columns not found in raw CSV (mapping/typo issue)
- **10** schema fields not yet in schema.yaml (expected — will be added by `astrodb-build-schema-generate`)
- **434** columns pass both checks

**Next steps:**
- Nullable violations: filter or fill null rows before ingest, or make the field nullable in the generated schema.
- Type mismatches: add a cast step in the ingestion script (dtype normalization).
- Missing schema fields are OK at this stage; `astrodb-build-schema-generate` will add them.
