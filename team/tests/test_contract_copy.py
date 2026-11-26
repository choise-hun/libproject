"""Regression tests for complete-copy preservation, not product behavior."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "contract_copy", Path(__file__).parents[1] / "tools/check_contract_copy.py")
copy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(copy)

SOURCE = '''# Actual feature contract

## OTHER Other step
Do not edit this step.

## VISIT-2 Visit
> **구현 Claude 필수 지침**:
> 1. Internal instruction.
> 2. Internal instruction.

### Contract
#### C1
| ID | Decision |
| --- | --- |
| G2 | Record once. |
| G3 | Show the complete original message. |
#### P4
```python
if not counted:
    return None
return message
```
#### P5
| Name | Given | When | Then | Guard |
| --- | --- | --- | --- | --- |
| original_test | no visit | enter | one record | |

## NEXT Next step
Keep next step intact.
'''


class CompleteCopyTests(unittest.TestCase):
    def setUp(self):
        self.base = copy.product_copy(SOURCE)

    def reject(self, candidate):
        with self.assertRaises(copy.CopyError):
            copy.check(SOURCE, candidate, "VISIT-2")

    def test_complete_copy_with_added_decision_passes(self):
        candidate = self.base.replace("#### P4", "| G11 | Selected layout. |\n#### P4")
        copy.check(SOURCE, candidate, "VISIT-2")

    def test_only_model_directives_are_removed(self):
        self.assertNotIn("Internal instruction", self.base)
        self.assertIn("Show the complete original message.", self.base)
        self.assertIn("if not counted:", self.base)

    def test_summarized_decisions_fail(self):
        self.reject(self.base.replace(
            "| G2 | Record once. |\n| G3 | Show the complete original message. |",
            "| G2~G3 | Same as baseline. |"))

    def test_referenced_pseudocode_fails(self):
        self.reject(self.base.replace(
            "```python\nif not counted:\n    return None\nreturn message\n```",
            "P4 remains as in baseline."))

    def test_test_names_without_assertions_fail(self):
        self.reject(self.base.replace(
            "| original_test | no visit | enter | one record | |",
            "original_test (unchanged)."))

    def test_other_step_change_fails(self):
        self.reject(self.base.replace("Keep next step intact.", "Rewritten."))

    def test_existing_empty_table_cell_can_be_filled(self):
        copy.check(SOURCE, self.base.replace(
            "| original_test | no visit | enter | one record | |",
            "| original_test | no visit | enter | one record | counted guard |"), "VISIT-2")

    def test_frozen_cell_cannot_be_replaced(self):
        self.reject(self.base.replace("one record", "two records"))

    def test_model_directives_in_candidate_fail(self):
        self.reject(SOURCE)

    def test_unknown_instruction_block_fails_closed(self):
        with self.assertRaises(copy.CopyError):
            copy.product_copy(SOURCE.replace(
                "> 2. Internal instruction.", "> Unknown instruction."))


if __name__ == "__main__":
    unittest.main()
