/-!
# Ontology (v8.0)
## Being, Existence & Categories

> **SYLVA Insight**: Ontology studies what exists and the categories of being. Central questions include the nature of existence, universals vs. particulars, and the structure of reality. SYLVA's hierarchy provides a formal ontology of levels of being.

**Author**: SYLVA Formalization Team
**Version**: v8.0
**Date**: 2026-07-25

## Imports
- Mathlib
- SylvaFormalization.SYLVA_Hierarchy
- SylvaFormalization.SYLVA_Meta
- SylvaFormalization.SYLVA_Duality
-/

import Mathlib
import SylvaFormalization.SYLVA_Hierarchy
import SylvaFormalization.SYLVA_Meta
import SylvaFormalization.SYLVA_Duality

namespace Sylva.Ontology

-- ============================================================================
-- Section 1: The Nature of Existence
-- ============================================================================

--  Existence as a property vs. a quantifier. Meinongianism: there are objects that do not exist. Free logic and the ontology of fiction. 

-- TODO(doc): **Theorem**: Russell: existence is not a property but a quantifier.
-- TODO(claim): russell_existence_quantifier — was theorem russell_existence_quantifier : True := trivial

-- ============================================================================
-- Section 2: Universals and Particulars
-- ============================================================================

--  Realism, nominalism, and trope theory. The problem of one over many. Armstrong's state-of-affairs ontology. 

-- TODO(doc): **Theorem**: Meinong: there are objects of which it is true that there are no such objects.
-- TODO(claim): meinong_nonexistent_objects — was theorem meinong_nonexistent_objects : True := trivial

-- TODO(doc): **Theorem**: Armstrong: universals exist as state-of-affairs constituents.
-- TODO(claim): armstrong_universals — was theorem armstrong_universals : True := trivial

-- ============================================================================
-- Section 3: Substance and Property
-- ============================================================================

--  Aristotelian substance and its modern descendants. Bundle theory vs. substratum theory. Bare particulars and their critics. 

-- TODO(doc): **Theorem**: Trope theory: properties are particularized, not repeatable.
-- TODO(claim): trope_particularity — was theorem trope_particularity : True := trivial

-- TODO(doc): **Theorem**: Bundle theory: objects are bundles of co-located properties.
-- TODO(claim): bundle_theory — was theorem bundle_theory : True := trivial

-- ============================================================================
-- Section 4: Possible Worlds
-- ============================================================================

--  Lewis' modal realism: concrete possible worlds. Actualism and ersatz worlds. Plantinga's individual essences. 

-- TODO(doc): **Theorem**: Substratum theory: objects require bare particular underlying properties.
-- TODO(claim): substratum_theory — was theorem substratum_theory : True := trivial

-- TODO(doc): **Theorem**: Lewis: possible worlds are concrete, spatiotemporally isolated universes.
-- TODO(claim): lewis_modal_realism — was theorem lewis_modal_realism : True := trivial

-- ============================================================================
-- Section 5: Events and Processes
-- ============================================================================

--  Davidson's event ontology. The ontology of action. Processes vs. events: Whitehead and the process tradition. 

-- TODO(doc): **Theorem**: Plantinga: possible worlds are maximal abstract states of affairs.
-- TODO(claim): plantinga_essences — was theorem plantinga_essences : True := trivial

-- TODO(doc): **Theorem**: Davidson: events are concrete particulars; actions are a species of event.
-- TODO(claim): davidson_events — was theorem davidson_events : True := trivial

-- ============================================================================
-- Section 6: Parts and Wholes
-- ============================================================================

--  Mereology: the calculus of parts. Universal composition vs. restricted composition. The special composition question. 

-- TODO(doc): **Theorem**: Universal composition: any objects compose a further object.
-- TODO(claim): mereology_universal_composition — was theorem mereology_universal_composition : True := trivial

-- TODO(doc): **Theorem**: Van Inwagen: only living organisms compose further objects.
-- TODO(claim): van_inwagen_organicism — was theorem van_inwagen_organicism : True := trivial

-- ============================================================================
-- Section 7: Ontological Dependence
-- ============================================================================

--  Grounding and ontological dependence. The structure of reality as a grounding hierarchy. Essential dependence and modal dependence. 

-- TODO(doc): **Theorem**: Grounding is irreflexive: nothing grounds itself.
-- TODO(claim): grounding_irreflexive — was theorem grounding_irreflexive : True := trivial

-- TODO(doc): **Theorem**: Grounding is asymmetric: if A grounds B, B does not ground A.
-- TODO(claim): grounding_asymmetric — was theorem grounding_asymmetric : True := trivial

-- ============================================================================
-- Section 8: Categories of Being
-- ============================================================================

--  Aristotle's categories and their modern descendants. Lowe's four-category ontology. The category-theoretic approach to ontology. 

-- TODO(doc): **Theorem**: Grounding is transitive: if A grounds B and B grounds C, A grounds C.
-- TODO(claim): grounding_transitive — was theorem grounding_transitive : True := trivial

-- TODO(doc): **Theorem**: Lowe: four categories — objects, kinds, attributes, modes.
-- TODO(claim): lowe_four_category — was theorem lowe_four_category : True := trivial

-- ============================================================================
-- Section 9: SYLVA Connection
-- ============================================================================

-- TODO(doc): **Theorem**: SYLVA hierarchy: levels of being form an ontological hierarchy.
-- TODO(claim): sylva_hierarchy_ontology — was theorem sylva_hierarchy_ontology : True := trivial

-- TODO(doc): **Theorem**: SYLVA: grounding structure mirrors the hierarchy of emergence.
-- TODO(claim): sylva_grounding_structure — was theorem sylva_grounding_structure : True := trivial

-- TODO(doc): **Theorem**: SYLVA universal symmetry: categories reflect universal structural patterns.
-- TODO(claim): sylva_categories_universal — was theorem sylva_categories_universal : True := trivial

-- ============================================================================
-- Section 10: Research Problems
-- ============================================================================

def problem_formal_ontology : String :=
  "Develop a formal ontology within SYLVA's type-theoretic framework"

def problem_grounding_formalization : String :=
  "Formalize the grounding relation within SYLVA"

def problem_modal_ontology : String :=
  "Integrate possible worlds semantics into SYLVA's hierarchy"

end Sylva.Ontology
