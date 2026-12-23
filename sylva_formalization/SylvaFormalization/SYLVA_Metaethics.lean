/-!
# Metaethics (v8.0)
## Moral Realism, Expressivism & Constructivism

> **SYLVA Insight**: Metaethics examines the nature of moral properties and statements. Are moral truths objective? What is the meaning of moral language? SYLVA's duality principle offers a framework for understanding the subjective-objective duality in ethics.

**Author**: SYLVA Formalization Team
**Version**: v8.0
**Date**: 2026-07-25

## Imports
- Mathlib
- SylvaFormalization.SYLVA_Hierarchy
- SylvaFormalization.SYLVA_Duality
- SylvaFormalization.SYLVA_Emergence
-/

import Mathlib
import SylvaFormalization.SYLVA_Hierarchy
import SylvaFormalization.SYLVA_Duality
import SylvaFormalization.SYLVA_Emergence

namespace Sylva.Metaethics

-- ============================================================================
-- Section 1: Moral Realism
-- ============================================================================

--  Moral realism: moral facts exist independently of our beliefs. Non-natural realism (Moore) and naturalist realism. The open question argument. 

-- TODO(doc): **Theorem**: Moore: 'good' is simple, non-natural; any natural property leaves open question.
-- TODO(claim): moore_open_question — was theorem moore_open_question : True := trivial

-- ============================================================================
-- Section 2: Expressivism
-- ============================================================================

--  Expressivism: moral statements express attitudes, not propositions. Ayer's emotivism and Blackburn's quasi-realism. The Frege-Geach problem. 

-- TODO(doc): **Theorem**: Ayer: moral statements express emotions, not propositions; unverifiable.
-- TODO(claim): ayer_emotivism — was theorem ayer_emotivism : True := trivial

-- TODO(doc): **Theorem**: Blackburn: expressivists can earn the right to realist-sounding discourse.
-- TODO(claim): blackburn_quasi_realism — was theorem blackburn_quasi_realism : True := trivial

-- ============================================================================
-- Section 3: Constructivism
-- ============================================================================

--  Moral constructivism: moral truths are constructed by ideal procedures. Rawls' reflective equilibrium and Korsgaard's Kantian constructivism. 

-- TODO(doc): **Theorem**: Frege-Geach: expressivism struggles with moral modus ponens.
-- TODO(claim): frege_geach_problem — was theorem frege_geach_problem : True := trivial

-- TODO(doc): **Theorem**: Rawls: moral principles justified by reflective equilibrium of judgments.
-- TODO(claim): rawls_reflective_equilibrium — was theorem rawls_reflective_equilibrium : True := trivial

-- ============================================================================
-- Section 4: Error Theory
-- ============================================================================

--  Mackie's error theory: all moral statements are false because moral properties do not exist. The argument from queerness and relativity. 

-- TODO(doc): **Theorem**: Korsgaard: moral obligations constructed by autonomous rational agents.
-- TODO(claim): korsgaard_kantian — was theorem korsgaard_kantian : True := trivial

-- TODO(doc): **Theorem**: Mackie: all moral statements are false; moral properties are queer.
-- TODO(claim): mackie_error_theory — was theorem mackie_error_theory : True := trivial

-- ============================================================================
-- Section 5: Moral Relativism
-- ============================================================================

--  Moral relativism: moral truths are relative to cultures or frameworks. Harman's relativism and the problem of moral disagreement. 

-- TODO(doc): **Theorem**: Mackie: moral disagreement supports error theory.
-- TODO(claim): mackie_relativity_argument — was theorem mackie_relativity_argument : True := trivial

-- TODO(doc): **Theorem**: Harman: moral judgments are relative to motivating attitudes.
-- TODO(claim): harman_relativism — was theorem harman_relativism : True := trivial

-- ============================================================================
-- Section 6: Moral Psychology
-- ============================================================================

--  The role of emotion in moral judgment. Hume's sentimentalist tradition vs. Kantian rationalism. Dual-process theories of moral cognition. 

-- TODO(doc): **Theorem**: Hume: reason is slave of passions; morality grounded in sentiment.
-- TODO(claim): hume_sentimentalism — was theorem hume_sentimentalism : True := trivial

-- TODO(doc): **Theorem**: Kant: morality grounded in pure practical reason; categorical imperative.
-- TODO(claim): kant_rationalism — was theorem kant_rationalism : True := trivial

-- ============================================================================
-- Section 7: Moral Motivation
-- ============================================================================

--  Internalism vs. externalism about moral motivation. The amoralist challenge. Moral judgment and moral action. 

-- TODO(doc): **Theorem**: Internalism: moral judgment necessarily motivates the judger.
-- TODO(claim): internalism_motivation — was theorem internalism_motivation : True := trivial

-- TODO(doc): **Theorem**: Externalism: amoralist can judge without motivation; coherence possible.
-- TODO(claim): externalism_amoralist — was theorem externalism_amoralist : True := trivial

-- ============================================================================
-- Section 8: Evolutionary Ethics
-- ============================================================================

--  Evolutionary debunking arguments: does evolution undermine moral realism? Street's Darwinian dilemma and its responses. 

-- TODO(doc): **Theorem**: Street: evolution either distorts moral beliefs or makes realism redundant.
-- TODO(claim): street_darwinian_dilemma — was theorem street_darwinian_dilemma : True := trivial

-- TODO(doc): **Theorem**: Evolutionary debunking: evolutionary origin undermines moral realism.
-- TODO(claim): evolutionary_debunking — was theorem evolutionary_debunking : True := trivial

-- ============================================================================
-- Section 9: SYLVA Connection
-- ============================================================================

-- TODO(doc): **Theorem**: SYLVA duality: moral truths have both subjective and objective aspects.
-- TODO(claim): sylva_duality_subjective_objective — was theorem sylva_duality_subjective_objective : True := trivial

-- TODO(doc): **Theorem**: SYLVA emergence: moral norms emerge from social interaction structures.
-- TODO(claim): sylva_emergence_moral_norms — was theorem sylva_emergence_moral_norms : True := trivial

-- TODO(doc): **Theorem**: SYLVA hierarchy: values occupy a level above individual agents.
-- TODO(claim): sylva_hierarchy_values — was theorem sylva_hierarchy_values : True := trivial

-- ============================================================================
-- Section 10: Research Problems
-- ============================================================================

def problem_moral_truth_formal : String :=
  "Formalize the notion of moral truth within SYLVA's duality framework"

def problem_constructivism_procedure : String :=
  "Define an ideal construction procedure for moral principles"

def problem_evolutionary_debunking : String :=
  "Assess whether evolutionary debunking undermines SYLVA-based ethics"

end Sylva.Metaethics
