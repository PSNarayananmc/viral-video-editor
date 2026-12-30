"""Registry of template renderers. A template is complete only when its renderer exists here."""
from .base import REGISTRY, register  # noqa: F401  (re-exported for templates.get_renderer)

from . import kt01_word_impact, ci02_chapter_card, dc01_highlight_captions, dc12_kit_captions  # noqa: E402,F401
from . import kt_group, dc_group, ci_group, tr_group, st_group, gm_group, ed_group, pc_sm_group, mi_ex_group, li_group  # noqa: F401
