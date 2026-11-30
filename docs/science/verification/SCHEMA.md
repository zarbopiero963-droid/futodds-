    # Master Scientific Formula Registry — schema

    Generated 2026-11-30 Europe/Rome (UTC+1) for PL-16_BATCH1 under owner mandates `t443u` and `t445u`.

    ## One registry

    The only registry file is
    `docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv` (511 rows, one per slot).
    `docs/scientific_registry/` contains only a pointer README. Cards do not
    constitute a second registry: they are dossiers *linked* to that CSV.

    ## Registry columns

    - `slot_id`
- `family`
- `name`
- `formula_provenance_class`
- `academic_source_citation`
- `doi_or_standard_ref`
- `equation_latex_or_spec`
- `variables_and_units`
- `assumptions_and_validity_domain`
- `required_data_inputs`
- `implementation_module`
- `implementation_symbol`
- `shared_symbol_warning`
- `independent_reference_method`
- `math_equivalence_state`
- `math_max_abs_error`
- `hard_test_state`
- `real_data_test_state`
- `predictive_oos_state`
- `overall_scientific_certification`
- `known_limitations`
- `catalog_technical_status`
- `verification_batch`
- `card_path`
- `card_json_path`
- `live_scope`

    ### Controlled vocabularies

    **`formula_provenance_class`** (never invent a vendor formula):

    - `STANDARD_SCIENTIFIC` — a classical / published method.
    - `VENDOR_DOCUMENTED_FUTODDS` — reserved for a formula taken from a
      documentary vendor source. **Unused in this batch: no such proof was
      available, and a reconstructed algorithm must not be attributed to Futodds.**
    - `PROPRIETARY_LAB_METHOD` — a FUTODDS laboratory definition, labelled as such.
    - `ALGORITHM_ARCHITECTURE_COMPONENT` — an engine, protocol or architecture
      that is not a single closed-form equation.
    - `UNRESOLVED` — a numeric ID without a recoverable name or formula.

    **`math_equivalence_state`**:

    - `VERIFIED_INDEPENDENT` — compared to an independent reference (SciPy,
      closed form, or from-scratch recode that does not call the code under test).
    - `PROPRIETARY_DEFINED_UNVERIFIED_EXTERNAL` — lab definition recorded, no
      external published reference.
    - `SPEC_DOCUMENTED` — specification written; independent numeric comparison
      not executed in this batch.
    - `NOT_YET_VERIFIED` — catalogued or staged, verification pending.
    - `UNRESOLVED` — no formula may be invented.
    - `DISCREPANCY_RECORDED` — **honest extension of the mandated vocabulary.**
      An independent check was performed and a mathematical mismatch was found.
      This state exists so a failure cannot be hidden as `NOT_YET_VERIFIED`.

    **`overall_scientific_certification`** is *not* implied by unit/hard/real-data tests:

    - `MATHEMATICALLY_VERIFIED_ONLY` — independent math agreement; no OOS scientific validation.
    - `SCIENTIFICALLY_VALIDATED_OOS` — reserved for a future OOS recertification
      with a current artefact. **Zero slots hold this state in Batch 1.**
    - `PROPRIETARY_LAB_UNVALIDATED` — lab definition, possibly arithmetically
      checked, not scientifically validated.
    - `NOT_CERTIFIED`
    - `UNRESOLVED`

    **`predictive_oos_state`**: `OOS_CERTIFIED` | `OOS_TESTED_SUPERSEDED` |
    `NOT_APPLICABLE_NON_PREDICTIVE` | `NOT_RUN`.

    The nine slots with a historical walk-forward artefact are
    `OOS_TESTED_SUPERSEDED` (pending temporal recertification). That artefact
    does **not** promote `scientifically_validated_oos`.

    **`doi_or_standard_ref`**: a real DOI (verified this batch), a book citation
    marked `NONE_APPLICABLE`, or `PENDING_LITERATURE_VERIFICATION`. Fabricated
    DOIs are forbidden.

    **`shared_symbol_warning`**: the 22 pre-existing shared symbols (54 of the
    136 implemented slots) must be flagged explicitly as aliases of one
    implementation, not as 54 independent formulas.

    **`real_data_test_state` in this batch is `NOT_RUN` for every slot.** Previous
    catalogue claims are recorded as history, not as a PL-16 result.

    ## Mandatory per-slot card fields (`t445u`)

    - `slot_id`
- `name`
- `family`
- `category`
- `subcategory`
- `scientific_description`
- `equation_latex`
- `derivation`
- `variables`
- `parameters_and_hyperparameters`
- `units`
- `statistical_assumptions`
- `theoretical_algorithm_steps`
- `required_data`
- `applicability_conditions`
- `edge_cases`
- `numeric_examples`
- `expected_results`
- `variants`
- `limitations`
- `academic_sources`
- `formula_dependencies`
- `prematch_live_applicability`
- `implementation_module`
- `implementation_symbol`
- `shared_symbol_warning`
- `independent_reference_method`
- `test_evidence`
- `math_equivalence_state`
- `math_max_abs_error`
- `hard_test_state`
- `real_data_test_state`
- `predictive_oos_state`
- `overall_scientific_certification`
- `formula_provenance_class`
- `scientific_version_history`

    Cards are stored as Markdown+LaTeX (human) and JSON (automation). Scientific
    version history is append-only and non-destructive.

    ## Completeness validator

    `scripts/validate_scientific_docs.py` checks all 511 cards, mandatory fields,
    the single-registry constraint, family counts, the 44 unresolved IDs, formula–code
    mapping, unjustified duplicates, and **fails closed** if any incomplete or
    unresolved slot claims `SCIENTIFICALLY_VALIDATED_OOS`,
    `MATHEMATICALLY_VERIFIED_ONLY`, or a verified math state.
