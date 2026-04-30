"""
Cozey · Compensation Guide (Streamlit)
======================================
Quick start:
    pip install streamlit
    streamlit run comp_tool_streamlit.py

Deploy to Streamlit Community Cloud:
    1. Push this file to a GitHub repo (public or private)
    2. Go to https://share.streamlit.io
    3. Click "New app", point it at the repo, set main file = comp_tool_streamlit.py
    4. Done — share the resulting URL with your team
"""

import re
import textwrap
import streamlit as st


def render_html(html: str) -> None:
    """Render arbitrary HTML inline without Streamlit's markdown parser
    misinterpreting indented multi-line strings as code blocks.

    Strips common leading whitespace AND collapses internal indentation
    so no line starts with 4+ spaces (which would trigger code-block mode).
    """
    cleaned = textwrap.dedent(html).strip()
    # Collapse any remaining leading whitespace on each line
    cleaned = "\n".join(line.lstrip() for line in cleaned.splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Cozey · Compensation Guide",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ============================================================
# COMPENSATION LOGIC (mirror of the HTML version)
# ============================================================
TIERS = [
    {"id": "xs", "label": "$0 – $499",       "min": 0,    "max": 499,        "ambassador": 25, "mgr": 25},
    {"id": "s",  "label": "$500 – $1,499",   "min": 500,  "max": 1499,       "ambassador": 15, "mgr": 20},
    {"id": "m",  "label": "$1,500 – $2,499", "min": 1500, "max": 2499,       "ambassador": 15, "mgr": 20},
    {"id": "l",  "label": "$2,500+ (AOV)",   "min": 2500, "max": float("inf"), "ambassador": 15, "mgr": 20},
]

def tier_for(value: float) -> dict:
    for t in TIERS:
        if t["min"] <= value <= t["max"]:
            return t
    return TIERS[0]

EFFORT = {
    "low":    {"label": "Low",    "desc": "Simple query, 0–1 effort drivers. Resolvable in one interaction with standard procedure.", "mult": 0.4, "color": "sage"},
    "medium": {"label": "Medium", "desc": "2–3 effort drivers. Customer needed extra steps, info, or a tailored solution.",            "mult": 0.7, "color": "amber"},
    "high":   {"label": "High",   "desc": "4+ effort drivers: repeat contacts, transfers, channel switching, or hassle factor.",       "mult": 1.0, "color": "rust"},
}

PATHS = {
    "product": {
        "label": "Product Issue",
        "icon": "📦",
        "desc": "Defect, damage on arrival, cosmetic concern, or functional problem with a product.",
        "steps": [
            ("Diagnose first",            "Is it a defect, care-related, or expected behavior? Ask for photos."),
            ("Offer solution, not money", "Exchange, replacement parts, or care guidance before a discount."),
            ("Partial refund as fallback","Only if customer declines replacement AND issue is real."),
        ],
        "default_effort": "medium",
    },
    "carrier": {
        "label": "Shipping / Carrier",
        "icon": "🚚",
        "desc": "Delay past EDD, no scans, missed appointment, lost, or damaged in transit.",
        "steps": [
            ("Solve the logistics",   "Escalate with carrier. Set a firm next-update promise."),
            ("Pair comp with a plan", "Never compensate without a resolution path (reship, refund, or ETA)."),
            ("Start at the low end",  "Increase only if carrier misses the committed timeline."),
        ],
        "default_effort": "medium",
    },
    "returns": {
        "label": "Return / Refund",
        "icon": "↩️",
        "desc": "Customer returning product, waiting on refund, or disputing return timing.",
        "steps": [
            ("Default to speed",           "Release the refund at the next valid checkpoint if no risk flags."),
            ("Hold only on concrete risk", "Mismatch, empty-box, no-scan, or policy exception."),
            ("No goodwill by default",     "Compensation only after preventable friction or missed SLA on our end."),
        ],
        "default_effort": "low",
    },
    "cx": {
        "label": "CX Mistake",
        "icon": "💬",
        "desc": "Wrong info given, forgotten ticket, conflicting answers, or solution that didn't work.",
        "steps": [
            ("Own it",                              "Acknowledge the mistake directly. No deflection."),
            ("Fix what went wrong",                 "Rebuild the plan and name a single point of contact."),
            ("Goodwill credit (future), not refund","Prefer future credit over cash refund — retains value to Cozey."),
        ],
        "default_effort": "low",
    },
}


# ============================================================
# DOCUMENTED SCENARIOS — specific playbooks from CH offer guides
# These OVERRIDE the generic calculator when applicable.
# Resolution-first; compensation only where the playbook specifies it.
# ============================================================
SCENARIOS = {
    "assembly": {
        "label": "Assembly & Setup",
        "icon": "🔧",
        "blurb": "Customer is mid-assembly or just finished and something doesn't look right. Most of these resolve with guidance — no compensation needed.",
        "items": [
            {
                "title": "General assembly direction confusion",
                "macro": "GenAssembly",
                "trigger": "Customer says pieces don't line up or won't lock in.",
                "resolution": "Confirm they're assembling **left to right** while standing in front. Out-of-sequence assembly cascades misalignment. Ask for a photo if still stuck.",
                "compensation": "None. Education only.",
            },
            {
                "title": "Atmosphere wobbling",
                "macro": "Atmoswobble",
                "trigger": "Customer reports backrests feel unstable.",
                "resolution": "Some movement is normal. First: disassemble + reassemble, check connectors are seated, install **right backrest first**, then left. Photo/video if still abnormal.",
                "compensation": "None at first. Move to replacement only after troubleshooting fails.",
            },
            {
                "title": "Atmosphere wobble persists after reassembly",
                "macro": "AtmosWobbleReplacement",
                "trigger": "Customer already reassembled, checked connectors, followed backrest order — wobble continues.",
                "resolution": "If a specific loose piece is identified → replace that piece. If not isolated → replace the full seat module to protect the experience.",
                "compensation": "Free replacement of affected piece(s).",
            },
            {
                "title": "Atmosphere backrests not flush",
                "macro": "—",
                "trigger": "Customer thinks backrests should sit perfectly flush across modules.",
                "resolution": "**Normal.** Atmosphere modules are stand-alone with no inter-module connectors. Don't position as a defect. Don't offer replacement. Invite photos for reassurance.",
                "compensation": "None.",
            },
            {
                "title": "Ciello backrest / V-connectors not catching",
                "macro": "CielloBackrests",
                "trigger": "Pieces look aligned but won't lock together.",
                "resolution": "Slightly separate, verify connectors are actually engaging, don't force misaligned pieces. Photo/video if it persists.",
                "compensation": "None. Education only.",
            },
            {
                "title": "Ciello 4.0 disassembly stuck",
                "macro": "Ciello4Dissassembly",
                "trigger": "Customer can't take the sofa apart.",
                "resolution": "Reverse assembly order: start with **right arm while facing the sofa**, lift upward with slight forward pressure, continue removing backrest then next module in reverse. Video if still stuck.",
                "compensation": "None. Education only.",
            },
            {
                "title": "Gaia cover with visible Velcro strip",
                "macro": "GaiaVelcro",
                "trigger": "Customer thinks Velcro strip should attach somewhere.",
                "resolution": "**Reassure.** Strip is for Ciello 4.0 (shared component). On Gaia, cover simply sits over the module. Optional photo to confirm.",
                "compensation": "None.",
            },
            {
                "title": "Bedframe gap looks like a defect",
                "macro": "Bedframe Gap",
                "trigger": "Customer thinks the frame-to-mattress gap is a flaw.",
                "resolution": "**Intentional.** Gap exists for bedding tuck-in; mattress sizes are standard Full/Queen/King. Larger gap with non-Cozey mattress is also normal.",
                "compensation": "None.",
            },
            {
                "title": "Storage bedframe — leg holes confusion",
                "macro": "—",
                "trigger": "Customer mistakes drawer-rail holes for leg holes.",
                "resolution": "Drawer-rail holes are see-through on the metal frame. Leg holes are **underneath the assembled frame**. Send the reference image.",
                "compensation": "None.",
            },
            {
                "title": "Ushi seat cover hard to fit",
                "macro": "—",
                "trigger": "Cover is difficult to get onto cushion.",
                "resolution": "Attach Velcro on **one end first** to anchor, then pull cover gradually over each side, then attach remaining Velcro.",
                "compensation": "None. Education only.",
            },
        ],
    },
    "wrong_parts": {
        "label": "Wrong / Missing Parts",
        "icon": "📭",
        "blurb": "Hardware, modules, or wrong items received. Resolution path depends on what's missing.",
        "items": [
            {
                "title": "Missing small hardware only",
                "macro": "MissingHardware",
                "trigger": "Missing legs, washers, screws, connectors, small assembly pieces.",
                "resolution": "Confirm exactly what's missing → verify stock → send the appropriate **HARDWARE BOX** (not individual N/A SKUs). Link the [Hardware Boxes article](https://cozey.zendesk.com/hc/en-us/articles/29476344988183).",
                "compensation": "None — replacement hardware solves it.",
            },
            {
                "title": "Missing hardware, but customer used their own",
                "macro": "NoHardwareNeeded",
                "trigger": "Customer already finished assembly with substitute parts.",
                "resolution": "Acknowledge inconvenience. Ask if they still want the correct hardware box. If no:",
                "compensation": "**$150 gift card OR $100 refund** for the inconvenience.",
            },
            {
                "title": "Missing one larger part (arm, seat, backrest, cushion, panel)",
                "macro": "MissingParts",
                "trigger": "An actual product piece is missing — not just hardware.",
                "resolution": "Confirm what was received → check for split shipment → verify stock → place SO for the missing piece. Don't use hardware box for modules.",
                "compensation": "None — replacement piece is the resolution.",
            },
            {
                "title": "Wrong parts received instead of correct hardware/pieces",
                "macro": "—",
                "trigger": "Customer got the wrong box or wrong items.",
                "resolution": "Confirm what was received → verify stock → send correct replacement. **If repeated SO error → escalate** (treat as higher effort).",
                "compensation": "Possible small goodwill if assembly was blocked or extra effort caused. Use generic calculator to size it.",
            },
            {
                "title": "Wrong color or wrong module received",
                "macro": "—",
                "trigger": 'e.g., ordered Sunset Beige Ciello XL, received Cypress Green backrest.',
                "resolution": "Before placing replacement, confirm: do box markings match contents? Photo of contents required. Determines whether mismatch is item, box, or both — avoids a second wrong shipment.",
                "compensation": "None upfront. If mix-up creates extra effort, size goodwill via generic calculator.",
            },
        ],
    },
    "warranty": {
        "label": "Warranty & Cozey Protection",
        "icon": "🛡️",
        "blurb": "Replacement decisions tied to warranty status, Cozey Protection, and wear-and-tear claims. Compensation is mostly free or fixed-price replacement, NOT a percentage of order value.",
        "items": [
            {
                "title": "Wear & tear WITH Cozey Protection",
                "macro": "CozeyProtectionApproved",
                "trigger": "Customer has Cozey Protection and wants to refresh worn modules/covers.",
                "resolution": "Approved through the protection plan. Make terms clear: **one-time use** for the modules/covers being replaced; once used, Protection no longer applies to those items.",
                "compensation": "**$49 per module replacement** OR **$49 for one box of all replacement covers**.",
            },
            {
                "title": "Wear & tear WITHOUT Cozey Protection",
                "macro": "CozeyProtectionNone",
                "trigger": "Spills, pet damage, urine/odor, accidents, general wear — and customer has no Protection.",
                "resolution": "**Do not offer free replacement.** Offer paid refresh path. Quote pricing for affected modules, covers, or combination. Keep tone warm and solution-focused.",
                "compensation": "None complimentary. Paid refresh quote only.",
            },
            {
                "title": "Defect within 5-year limited warranty",
                "macro": "5YearWarrantyApproved",
                "trigger": "Within warranty + appears to be a defect under normal use (creaking, seam loosening, stitch/zipper failure, finish peeling, mechanism failure, structural defect).",
                "resolution": "Confirm affected piece(s) → arrange free replacement of the **affected module/part only**. Don't overpromise full-set replacement without separate approval.",
                "compensation": "Free replacement of affected piece(s).",
            },
            {
                "title": "Defect outside 5-year limited warranty",
                "macro": "5YearWarrantyExpired",
                "trigger": "Order is past 5-year window.",
                "resolution": "**Do not approve free replacement.** Offer paid replacement path with quote for specific modules/covers needed.",
                "compensation": "None complimentary. Paid replacement quote only.",
            },
            {
                "title": "What usually fits warranty",
                "macro": "—",
                "trigger": "Internal reference for triaging warranty claims.",
                "resolution": "**Usually fits** (within 5yr, normal use): creaking/squeaking, seam loosening, stitch/zipper failure, finish peeling, mechanism failure, defect-related foam/structural issue.\n\n**Does NOT fit**: spills, wine stains, pet scratches/urine, odor damage, general wear, accidental damage, damage from DIY structural changes.",
                "compensation": "—",
            },
        ],
    },
    "fabric": {
        "label": "Fabric & Pilling",
        "icon": "🧵",
        "blurb": "Pilling, stains, rips. Pilling has a strict one-time-exception rule — check ticket history before offering.",
        "items": [
            {
                "title": "Pilling, first-time (no prior cover replacement)",
                "macro": "PILLING",
                "trigger": "Customer reports pilling after short use, no previous pilling claim.",
                "resolution": "Make a one-time exception. Be transparent it's one-time and won't be repeated for the same concern.",
                "compensation": "**Free replacement covers for affected pieces + complimentary pilling shaver.**",
            },
            {
                "title": "Pilling repeat — but one-time exception was NOT clearly stated before",
                "macro": "PillingRepeat",
                "trigger": "Customer got pilling covers before, but prior ticket didn't clearly set the one-time expectation.",
                "resolution": "Honor it now. Set the expectation explicitly this time: this serves as the one-time exception, no further pilling cover replacements going forward.",
                "compensation": "**Free replacement covers + pilling shaver** (final time).",
            },
            {
                "title": "Pilling repeat — one-time exception WAS clearly stated",
                "macro": "PillingDenied",
                "trigger": "Prior notes confirm the one-time exception was already explained.",
                "resolution": "**Hold the line gently.** No further free covers for the same pilling concern. Offer care tips. Review separately if any other condition has changed beyond pilling.",
                "compensation": "None. Care guidance only.",
            },
            {
                "title": "Original sofa model pilling (legacy, within 5yr warranty)",
                "macro": "OriginalPilling",
                "trigger": "Customer has the Original model, within warranty, hasn't yet been offered the legacy path.",
                "resolution": "Offer free covers but flag the **4–7 month production timeline**. If customer can't wait, offer the alternative below — note this **closes out the pilling warranty** going forward.",
                "compensation": "**Free cover replacement (4–7 mo wait) OR 50% refund on the sofa** (closes pilling warranty).",
            },
            {
                "title": "Atmosphere earlier performance fabric",
                "macro": "atmospherepilling",
                "trigger": "Customer has Atmosphere in the earlier performance fabric.",
                "resolution": "Move straight to free full cover replacement in **chenille or newer performance fabric** (improved thread density). Offer free swatches if they want to compare.",
                "compensation": "**Free full cover replacement in chenille or new performance fabric + free swatches.**",
            },
            {
                "title": "Stains or rips noticed on arrival",
                "macro": "fabricstains",
                "trigger": "Customer opens box on day one and finds stains or rips.",
                "resolution": "**Stains:** offer cleaning tips first; if customer prefers to keep as-is, offer discount-to-keep; otherwise free replacement cover. **Rips:** go straight to free replacement cover.",
                "compensation": "Stains: cleaning tips → discount-to-keep (size via generic calculator) → free replacement. Rips: free replacement.",
            },
        ],
    },
}


GIFT_CARD_UPLIFT = 1.25  # Gift card = cash refund × 1.25 (25% bump)


def gift_card_amount(cash_amount: float) -> int:
    """Convert a cash refund amount into the equivalent gift card offer.
    Always rounds UP to the nearest $5 so the customer gets at least the
    full 25% uplift, never less."""
    if not cash_amount:
        return 0
    raw = cash_amount * GIFT_CARD_UPLIFT
    return int(((raw + 4.999) // 5) * 5)


def round_to_five(n: float) -> int:
    """Round a cash refund to the nearest $5. Ties go DOWN (e.g., $82.50 → $80)
    to keep offers conservative. Examples: $82 → $80, $83 → $85, $87 → $85."""
    if not n:
        return 0
    # Subtract a tiny epsilon so .5 cases round down instead of up
    return int(round((n - 0.01) / 5) * 5)


def compute_recommendation(path_key: str, effort_key: str, order_value: float) -> dict:
    path = PATHS[path_key]
    tier = tier_for(order_value)
    sev = EFFORT[effort_key]

    start_pct = max(0, tier["ambassador"] * sev["mult"])
    dollar_amount = round_to_five((start_pct / 100) * order_value)

    # Three-tier approval model:
    #   - Ambassador: self-serve up to their cap
    #   - TL/Manager OK: verbal heads-up only — they just need to know
    #   - TL/Manager Approval: formal approval required for 25% exceptional tier
    approval, approval_color, approval_note = "Ambassador", "sage", "Self-serve. No sign-off needed."
    if start_pct > tier["ambassador"]:
        approval, approval_color = "TL / Manager OK", "amber"
        approval_note = "Quick verbal heads-up to TL or manager on shift before quoting."
    if start_pct > tier["mgr"]:
        approval, approval_color = "TL / Manager Approval", "rust"
        approval_note = "Formal approval required. TL or manager must sign off before quoting."

    amb_dollar = round_to_five((tier["ambassador"] / 100) * order_value)
    mgr_dollar = round_to_five((tier["mgr"] / 100) * order_value)
    exc_dollar = round_to_five(0.25 * order_value)

    return {
        "pct": start_pct,
        "dollar": dollar_amount,
        "gift_card": gift_card_amount(dollar_amount),
        "tier": tier,
        "sev": sev,
        "path": path,
        "approval": approval,
        "approval_color": approval_color,
        "approval_note": approval_note,
        "ceilings": {
            "ambassador":  {
                "pct": tier["ambassador"],
                "dollar": amb_dollar,
                "gift_card": gift_card_amount(amb_dollar),
            },
            "mgr": {
                "pct": tier["mgr"],
                "dollar": mgr_dollar,
                "gift_card": gift_card_amount(mgr_dollar),
            },
            "exceptional": {
                "pct": 25,
                "dollar": exc_dollar,
                "gift_card": gift_card_amount(exc_dollar),
            },
        },
    }


# ============================================================
# CSS — match the HTML version's editorial/utility aesthetic
# ============================================================
render_html("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500;9..144,600;9..144,700&family=Inter+Tight:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap">

<style>
    :root {
        --ink: #1a1a1a;
        --ink-soft: #3d3d3d;
        --ink-muted: #6b6b6b;
        --paper: #faf8f3;
        --paper-raised: #ffffff;
        --line: #e5e0d5;
        --line-strong: #c9c2b0;
        --sage: #5a7d5a;
        --sage-bg: #eaf0e5;
        --amber: #b87333;
        --amber-bg: #f5ead8;
        --rust: #a0432a;
        --rust-bg: #f2dfd4;
        --crimson: #7a1e1e;
        --crimson-bg: #ecd4d0;
        --accent: #2c4a3e;
    }

    /* Page background */
    .stApp { background: var(--paper); }
    .main .block-container { padding-top: 2rem; padding-bottom: 4rem; max-width: 960px; }

    /* Hide Streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }

    /* Typography */
    html, body, [class*="st-"], .stApp, p, li, span, div { font-family: 'Inter Tight', 'Helvetica Neue', sans-serif; color: var(--ink); }
    .font-display { font-family: 'Fraunces', Georgia, serif !important; font-optical-sizing: auto; }
    .font-mono { font-family: 'JetBrains Mono', 'SF Mono', Menlo, monospace !important; }

    /* Header block */
    .cz-eyebrow { font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--ink-muted); margin-bottom: 4px; }
    .cz-title { font-family: 'Fraunces', Georgia, serif; font-size: 36px; font-weight: 500; letter-spacing: -0.02em; line-height: 1; font-style: italic; margin: 0 0 24px 0; padding-bottom: 24px; border-bottom: 1px solid var(--line); }
    .cz-title em { font-style: normal; font-weight: 400; }
    .cz-lede { font-family: 'Fraunces', Georgia, serif; font-size: 22px; line-height: 1.4; font-weight: 300; color: var(--ink-soft); margin: 24px 0 32px 0; }
    .cz-lede em { font-style: italic; }

    /* Section labels */
    .cz-section-label { font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--ink); font-weight: 500; margin-bottom: 4px; }
    .cz-section-sub { font-size: 13px; color: var(--ink-muted); margin-bottom: 14px; }

    /* Cards */
    .cz-card { background: var(--paper-raised); border: 1px solid var(--line); border-radius: 4px; padding: 22px 24px; margin-bottom: 14px; }
    .cz-card-title { font-family: 'Fraunces', Georgia, serif; font-size: 20px; font-weight: 500; letter-spacing: -0.01em; margin-bottom: 6px; }
    .cz-card-icon { font-size: 22px; margin-right: 10px; }
    .cz-card-desc { font-size: 13.5px; line-height: 1.5; color: var(--ink-muted); margin: 0; }

    /* Step blocks */
    .cz-step { display: grid; grid-template-columns: 48px 1fr; gap: 18px; padding: 16px 20px; background: var(--paper-raised); border: 1px solid var(--line); border-radius: 4px; margin-bottom: 10px; }
    .cz-step-num { font-family: 'Fraunces', Georgia, serif; font-size: 28px; font-style: italic; color: var(--amber); line-height: 1; font-weight: 400; }
    .cz-step-title { font-family: 'Fraunces', Georgia, serif; font-size: 17px; font-weight: 600; margin-bottom: 3px; }
    .cz-step-detail { font-size: 13.5px; color: var(--ink-soft); line-height: 1.5; }

    /* Result block */
    .cz-result-label { font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--ink-muted); margin-bottom: 12px; }
    .cz-result-headline { font-family: 'Fraunces', Georgia, serif; font-size: 56px; line-height: 1; font-weight: 500; letter-spacing: -0.03em; color: var(--ink); margin: 0; }

    /* Offer pair — gift card lead, refund alternative */
    .cz-offer-pair { display: grid; grid-template-columns: 1fr auto 1fr; gap: 14px; align-items: stretch; margin: 12px 0 4px 0; }
    .cz-offer { padding: 16px 18px; border-radius: 4px; }
    .cz-offer-primary { background: var(--sage-bg); border: 1px solid var(--sage); }
    .cz-offer-secondary { background: var(--paper); border: 1px solid var(--line); }
    .cz-offer-tag { font-family: 'JetBrains Mono', monospace; font-size: 9.5px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--ink-muted); margin-bottom: 6px; }
    .cz-offer-primary .cz-offer-tag { color: var(--sage); font-weight: 600; }
    .cz-offer-amount { font-family: 'Fraunces', Georgia, serif; font-size: 38px; line-height: 1; font-weight: 500; letter-spacing: -0.02em; color: var(--ink); }
    .cz-offer-divider { display: flex; align-items: center; font-family: 'Fraunces', Georgia, serif; font-style: italic; color: var(--ink-muted); font-size: 16px; }

    /* Approval note */
    .cz-approval-note { font-size: 12.5px; color: var(--ink-muted); line-height: 1.5; margin-top: 10px; padding-left: 2px; font-style: italic; }

    /* Ceiling secondary text (refund amount alongside gift card) */
    .cz-ceiling-secondary { font-family: 'JetBrains Mono', monospace; font-size: 12px; color: var(--ink-muted); font-weight: 400; }

    /* Tier explanation rows in the Reference table */
    .cz-tier-note { display: grid; grid-template-columns: 180px 1fr; gap: 16px; padding: 12px 16px; background: var(--paper-raised); border-left: 3px solid; border-radius: 2px; font-size: 13px; line-height: 1.5; color: var(--ink-soft); }
    .cz-tier-note-sage { border-left-color: var(--sage); }
    .cz-tier-note-amber { border-left-color: var(--amber); }
    .cz-tier-note-rust { border-left-color: var(--rust); }
    .cz-tier-note-label { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--ink); font-weight: 600; }
    .cz-tier-note-sage .cz-tier-note-label { color: var(--sage); }
    .cz-tier-note-amber .cz-tier-note-label { color: var(--amber); }
    .cz-tier-note-rust .cz-tier-note-label { color: var(--rust); }
    .cz-result-pct { font-size: 22px; font-style: italic; font-weight: 400; color: var(--ink-muted); margin-left: 12px; }

    /* Badges */
    .cz-badge { display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; font-family: 'JetBrains Mono', monospace; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; border-radius: 2px; font-weight: 500; margin-right: 8px; margin-top: 10px; }
    .cz-badge-sage    { color: var(--sage);    background: var(--sage-bg); }
    .cz-badge-amber   { color: var(--amber);   background: var(--amber-bg); }
    .cz-badge-rust    { color: var(--rust);    background: var(--rust-bg); }
    .cz-badge-crimson { color: var(--crimson); background: var(--crimson-bg); }

    /* Ceiling tiles */
    .cz-ceiling-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2px; margin-top: 12px; }
    .cz-ceiling { padding: 12px 14px; border-left: 2px solid; }
    .cz-ceiling.exception { border-left-width: 3px; }
    .cz-ceiling-label { font-family: 'JetBrains Mono', monospace; font-size: 9.5px; letter-spacing: 0.12em; text-transform: uppercase; font-weight: 500; margin-bottom: 4px; }
    .cz-ceiling-dollar { font-family: 'Fraunces', Georgia, serif; font-size: 18px; font-weight: 600; color: var(--ink); }
    .cz-ceiling-pct { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: var(--ink-muted); margin-top: 2px; }
    .ceil-sage  { background: var(--sage-bg);  border-color: var(--sage); }
    .ceil-sage  .cz-ceiling-label  { color: var(--sage); }
    .ceil-amber { background: var(--amber-bg); border-color: var(--amber); }
    .ceil-amber .cz-ceiling-label  { color: var(--amber); }
    .ceil-rust  { background: var(--rust-bg);  border-color: var(--rust); }
    .ceil-rust  .cz-ceiling-label  { color: var(--rust); }

    /* Warning callout */
    .cz-warning { margin-top: 14px; padding: 10px 12px; background: var(--rust-bg); border-radius: 3px; display: flex; gap: 10px; align-items: flex-start; }
    .cz-warning-icon { color: var(--rust); flex-shrink: 0; font-size: 16px; }
    .cz-warning-text { font-size: 12.5px; line-height: 1.5; color: var(--ink-soft); }
    .cz-warning-text strong { color: var(--rust); }

    /* Principles list */
    .cz-principle { display: grid; grid-template-columns: 44px 1fr; gap: 16px; align-items: baseline; margin-bottom: 14px; }
    .cz-principle-num { font-family: 'JetBrains Mono', monospace; font-size: 11px; color: var(--amber); letter-spacing: 0.1em; }
    .cz-principle-title { font-family: 'Fraunces', Georgia, serif; font-size: 16px; font-weight: 600; margin-bottom: 2px; }
    .cz-principle-body { font-size: 13.5px; line-height: 1.55; color: var(--ink-soft); }

    /* Tables */
    .cz-table { width: 100%; border-collapse: collapse; font-size: 13px; background: var(--paper-raised); border: 1px solid var(--line); border-radius: 4px; overflow: hidden; }
    .cz-table th { padding: 10px 16px; text-align: left; font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.15em; text-transform: uppercase; font-weight: 500; color: var(--ink-muted); background: var(--paper); border-bottom: 1px solid var(--line); }
    .cz-table th.exc { color: var(--rust); }
    .cz-table td { padding: 12px 16px; font-size: 13px; }
    .cz-table td.mono { font-family: 'JetBrains Mono', monospace; }
    .cz-table td.exc-cell { color: var(--rust); font-family: 'JetBrains Mono', monospace; }
    .cz-table tr:not(:last-child) td { border-bottom: 1px solid var(--line); }

    /* Streamlit native widget tweaks — match aesthetic */
    .stRadio > label, .stNumberInput > label, .stSelectbox > label, .stSlider > label {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 10px !important;
        letter-spacing: 0.18em !important;
        text-transform: uppercase !important;
        color: var(--ink-muted) !important;
    }
    div[data-testid="stRadio"] label p { font-size: 13.5px; color: var(--ink-soft); }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; border-bottom: 1px solid var(--line); }
    .stTabs [data-baseweb="tab"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 11px !important;
        letter-spacing: 0.15em !important;
        text-transform: uppercase !important;
        font-weight: 500 !important;
        color: var(--ink-muted) !important;
        background: transparent !important;
        padding: 4px 0 !important;
    }
    .stTabs [aria-selected="true"] { color: var(--ink) !important; border-bottom-color: var(--ink) !important; }

    /* Buttons */
    .stButton > button {
        background: var(--paper-raised);
        border: 1px solid var(--line);
        border-radius: 4px;
        color: var(--ink);
        font-family: 'Inter Tight', sans-serif;
        font-size: 13.5px;
        padding: 10px 16px;
        transition: all 0.15s ease;
    }
    .stButton > button:hover { border-color: var(--ink); transform: translateY(-1px); color: var(--ink); }
    .stButton > button:focus { box-shadow: none !important; }

    /* Compare rows */
    .cz-compare { display: grid; grid-template-columns: 1fr 24px 1fr; gap: 12px; align-items: center; margin-bottom: 16px; }
    .cz-compare-before { font-size: 12.5px; color: var(--ink-muted); text-decoration: line-through; line-height: 1.5; }
    .cz-compare-after { font-size: 13px; color: var(--ink); line-height: 1.5; font-weight: 500; }
    .cz-compare-arrow { color: var(--amber); justify-self: center; font-size: 16px; }

    /* Info callout */
    .cz-info { margin-top: 12px; font-size: 12.5px; color: var(--ink-muted); line-height: 1.55; display: flex; gap: 8px; }
    .cz-info-icon { flex-shrink: 0; margin-top: 2px; color: var(--amber); }

    /* Effort definition rows */
    .cz-effort-row { display: grid; grid-template-columns: 140px 1fr; gap: 20px; padding: 14px 18px; background: var(--paper-raised); border: 1px solid var(--line); border-radius: 3px; margin-bottom: 10px; align-items: center; }
    .cz-effort-mult { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: var(--ink-muted); margin-top: 6px; }
    .cz-effort-desc { font-size: 13.5px; color: var(--ink-soft); line-height: 1.55; }

    /* Scenario cards — native <details>/<summary>, no Streamlit widget */
    .cz-scenario {
        background: var(--paper-raised);
        border: 1px solid var(--line);
        border-radius: 4px;
        margin-bottom: 8px;
        overflow: hidden;
        transition: border-color 0.15s ease;
    }
    .cz-scenario:hover { border-color: var(--line-strong); }
    .cz-scenario[open] { border-color: var(--ink); }
    .cz-scenario-summary {
        display: flex;
        align-items: center;
        gap: 4px;
        padding: 14px 18px;
        cursor: pointer;
        list-style: none;
        user-select: none;
        font-family: 'Fraunces', Georgia, serif;
    }
    .cz-scenario-summary::-webkit-details-marker { display: none; }
    .cz-scenario-summary::marker { content: ''; }
    .cz-scenario-chevron {
        color: var(--amber);
        font-size: 18px;
        font-weight: 400;
        transition: transform 0.2s ease;
        display: inline-block;
        margin-right: 6px;
        line-height: 1;
    }
    .cz-scenario[open] .cz-scenario-chevron { transform: rotate(90deg); }
    .cz-scenario-title {
        font-family: 'Fraunces', Georgia, serif;
        font-size: 16px;
        font-weight: 500;
        color: var(--ink);
        letter-spacing: -0.005em;
    }
    .cz-scenario-body {
        padding: 4px 22px 20px 38px;
        border-top: 1px dashed var(--line);
        margin-top: 2px;
    }
    .cz-scenario-label {
        font-family: 'JetBrains Mono', monospace;
        font-size: 10px;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        color: var(--ink-muted);
        margin: 14px 0 6px 0;
    }
    .cz-scenario-text {
        font-size: 13.5px;
        color: var(--ink-soft);
        line-height: 1.55;
    }
    .cz-comp-box {
        padding: 10px 14px;
        border-left: 2px solid;
        border-radius: 2px;
        font-size: 13.5px;
        color: var(--ink);
        line-height: 1.5;
        font-weight: 500;
        margin-top: 4px;
    }
    .cz-comp-sage  { background: var(--sage-bg);  border-left-color: var(--sage); }
    .cz-comp-amber { background: var(--amber-bg); border-left-color: var(--amber); }
    .cz-comp-rust  { background: var(--rust-bg);  border-left-color: var(--rust); }
</style>
""")


# ============================================================
# PASSWORD GATE
# ============================================================
# The password lives in Streamlit's secrets manager — NOT in this code,
# NOT in the GitHub repo. To set or change it:
#   1. Go to share.streamlit.io and open this app
#   2. Click ⋮ → Settings → Secrets
#   3. Add a line: APP_PASSWORD = "your-password-here"
#   4. Save — the app reloads automatically
def check_password() -> bool:
    """Returns True only if the user has entered the correct password."""
    # Already authenticated this session — let them through
    if st.session_state.get("authenticated", False):
        return True

    # Get the expected password from Streamlit secrets
    try:
        expected = st.secrets["APP_PASSWORD"]
    except (KeyError, FileNotFoundError):
        st.error(
            "⚠️ Password not configured. App owner: go to ⋮ → Settings → Secrets "
            "and add `APP_PASSWORD = \"your-password\"`."
        )
        return False

    # Render the password screen
    render_html("""
        <div style="max-width:440px;margin:80px auto 0 auto;text-align:center;">
            <div class="font-mono" style="font-size:10px;letter-spacing:0.2em;text-transform:uppercase;color:var(--ink-muted);margin-bottom:8px;">
                Cozey · Customer Happiness
            </div>
            <h1 class="font-display" style="margin:0 0 12px 0;font-size:36px;font-weight:500;letter-spacing:-0.02em;font-style:italic;line-height:1;">
                Compensation <span style="font-style:normal;font-weight:400;">Guide</span>
            </h1>
            <p style="color:var(--ink-muted);font-size:14px;margin:0 0 32px 0;line-height:1.5;">
                Internal tool. Enter the team password to continue.
            </p>
        </div>
    """)

    # Center the input using a 3-column layout
    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        entered = st.text_input(
            "Password",
            type="password",
            label_visibility="collapsed",
            placeholder="Password",
            key="pw_input",
        )
        if entered:
            if entered == expected:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Incorrect password.")

    return False


if not check_password():
    st.stop()


# ============================================================
# SESSION STATE — track which path is selected
# ============================================================
if "selected_path" not in st.session_state:
    st.session_state.selected_path = None
if "effort" not in st.session_state:
    st.session_state.effort = "medium"
if "order_value" not in st.session_state:
    st.session_state.order_value = 2800

def select_path(key: str):
    st.session_state.selected_path = key
    st.session_state.effort = PATHS[key]["default_effort"]

def go_home():
    st.session_state.selected_path = None


# ============================================================
# HEADER
# ============================================================
render_html("""
<div class="cz-eyebrow">Cozey · Customer Happiness</div>
<h1 class="cz-title">Compensation <em>Guide</em></h1>
""")


# ============================================================
# TABS — Decide / Reference
# ============================================================
tab_decide, tab_scenarios, tab_reference = st.tabs(["DECIDE", "SCENARIOS", "REFERENCE"])

# ------------------------------------------------------------
# DECIDE TAB
# ------------------------------------------------------------
with tab_decide:

    # ---- HOME (no path selected) ----
    if st.session_state.selected_path is None:
        render_html("""
        <p class="cz-lede">
            Four situations. One conservative framework.
            <em>Solve the problem first — compensation anchors the apology, it doesn't replace the fix.</em>
        </p>
        <div class="cz-info" style="margin: -16px 0 28px 0;">
            <span class="cz-info-icon">💡</span>
            <div>
                Before using the calculator below, check the <strong>Scenarios</strong> tab — common situations like assembly, missing parts, warranty, and pilling have documented playbooks with established resolutions.
            </div>
        </div>
        <div class="cz-section-label" style="margin-bottom: 12px;">What happened? — pick one</div>
        """)

        # 2x2 grid of situation cards using columns
        path_keys = list(PATHS.keys())
        for row_start in (0, 2):
            cols = st.columns(2)
            for i, col in enumerate(cols):
                key = path_keys[row_start + i]
                p = PATHS[key]
                with col:
                    render_html(f"""
                    <div class="cz-card">
                        <div style="display:flex;align-items:center;margin-bottom:8px;">
                            <span class="cz-card-icon">{p['icon']}</span>
                            <span class="cz-card-title">{p['label']}</span>
                        </div>
                        <p class="cz-card-desc">{p['desc']}</p>
                    </div>
                    """)
                    st.button(f"Start →", key=f"start_{key}", on_click=select_path, args=(key,), use_container_width=True)

        # Principles
        render_html("""
        <div style="margin-top: 40px; padding: 24px 28px; background: var(--paper-raised); border: 1px solid var(--line); border-radius: 4px;">
            <div class="cz-section-label" style="margin-bottom: 16px;">Four rules that govern everything</div>
            <div class="cz-principle">
                <div class="cz-principle-num">01</div>
                <div>
                    <div class="cz-principle-title">Solve, then compensate.</div>
                    <div class="cz-principle-body">A reship, replacement, or clear ETA is always the first move. Money is the last lever, not the first.</div>
                </div>
            </div>
            <div class="cz-principle">
                <div class="cz-principle-num">02</div>
                <div>
                    <div class="cz-principle-title">Start low. Escalate only if needed.</div>
                    <div class="cz-principle-body">Quote at the bottom of the range. Raise it only if the customer refuses the solution or commitments are missed.</div>
                </div>
            </div>
            <div class="cz-principle">
                <div class="cz-principle-num">03</div>
                <div>
                    <div class="cz-principle-title">25% is exceptional — never routine.</div>
                    <div class="cz-principle-body">On a $3,000 order, 25% is <strong style="color:var(--rust)">$750</strong>. Ambassadors self-serve up to 15% on most orders. Above that, a quick verbal OK from a TL or manager is enough — until you hit the 25% exceptional tier, which only a TL or manager can actually authorize.</div>
                </div>
            </div>
            <div class="cz-principle">
                <div class="cz-principle-num">04</div>
                <div>
                    <div class="cz-principle-title">Goodwill ≠ default.</div>
                    <div class="cz-principle-body">Compensation is triggered by preventable friction on our side, not by customer displeasure alone.</div>
                </div>
            </div>
            <div class="cz-principle">
                <div class="cz-principle-num">05</div>
                <div>
                    <div class="cz-principle-title">Lead with gift cards.</div>
                    <div class="cz-principle-body">Always offer the gift card amount first — it's <strong>25% higher</strong> than the cash equivalent, more appetizing for the customer, and keeps value with Cozey. Cash refund stays available as the alternative.</div>
                </div>
            </div>
        </div>
        """)

    # ---- PATH VIEW (path selected) ----
    else:
        path_key = st.session_state.selected_path
        path = PATHS[path_key]

        st.button("← All situations", on_click=go_home, key="back_home")

        render_html(f"""
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:6px;margin-top:10px;">
            <span style="font-size:24px;">{path['icon']}</span>
            <h2 class="font-display" style="margin:0;font-size:32px;font-weight:500;letter-spacing:-0.02em;">{path['label']}</h2>
        </div>
        <p style="color:var(--ink-muted);margin:0 0 28px 0;font-size:15px;">{path['desc']}</p>
        """)

        # PLAYBOOK
        render_html('<div class="cz-section-label">The 3-step playbook</div>')
        render_html('<div class="cz-section-sub">Do them in order. Only advance if the previous step didn\'t land.</div>')

        for i, (title, detail) in enumerate(path["steps"], 1):
            render_html(f"""
            <div class="cz-step">
                <div class="cz-step-num">{i}</div>
                <div>
                    <div class="cz-step-title">{title}</div>
                    <div class="cz-step-detail">{detail}</div>
                </div>
            </div>
            """)

        # CALCULATOR
        render_html('<div class="cz-section-label" style="margin-top:32px;">📐 Offer calculator</div>')
        render_html('<div class="cz-section-sub">Inputs scale the recommendation down for high-value orders.</div>')

        with st.container(border=True):
            # Customer Effort
            effort_options = list(EFFORT.keys())
            effort_labels = [f"{EFFORT[k]['label']} — {EFFORT[k]['desc']}" for k in effort_options]
            current_idx = effort_options.index(st.session_state.effort)

            chosen = st.radio(
                "Customer Effort",
                options=effort_options,
                format_func=lambda k: f"{EFFORT[k]['label']} — {EFFORT[k]['desc']}",
                index=current_idx,
                key="effort_radio",
            )
            st.session_state.effort = chosen

            # Order value
            ov = st.number_input(
                "Order value (pre-tax)",
                min_value=0,
                value=int(st.session_state.order_value),
                step=50,
                key="order_value_input",
            )
            st.session_state.order_value = ov

            # Quick presets
            preset_cols = st.columns(5)
            for i, v in enumerate([150, 800, 1800, 2800, 3500]):
                with preset_cols[i]:
                    if st.button(f"${v:,}", key=f"preset_{v}", use_container_width=True):
                        st.session_state.order_value = v
                        st.rerun()

            # Compute & display result
            result = compute_recommendation(path_key, st.session_state.effort, st.session_state.order_value)

            render_html(f"""
            <div class="font-mono" style="font-size:10.5px;color:var(--ink-muted);letter-spacing:0.05em;margin-top:6px;margin-bottom:20px;">
                Tier: <span style="color:var(--ink);">{result['tier']['label']}</span>
            </div>
            """)

            # Result headline — lead with gift card, show refund as alternative
            render_html(f"""
            <hr style="border:none;border-top:1px dashed var(--line-strong);margin:0 0 20px 0;">
            <div class="cz-result-label">Recommended offer · {result['pct']:.1f}%</div>
            <div class="cz-offer-pair">
                <div class="cz-offer cz-offer-primary">
                    <div class="cz-offer-tag">Lead with this · Gift card</div>
                    <div class="cz-offer-amount">${result['gift_card']:,}</div>
                </div>
                <div class="cz-offer-divider">or</div>
                <div class="cz-offer cz-offer-secondary">
                    <div class="cz-offer-tag">Alternative · Cash refund</div>
                    <div class="cz-offer-amount">${result['dollar']:,}</div>
                </div>
            </div>
            <div style="margin-top:14px;">
                <span class="cz-badge cz-badge-{result['approval_color']}">{result['approval']}</span>
                <span class="cz-badge cz-badge-{result['sev']['color']}">{result['sev']['label']} effort</span>
            </div>
            <div class="cz-approval-note">{result['approval_note']}</div>
            """)

            # Ceilings grid — show gift card AND refund for each tier
            ceilings_html = f"""
            <div style="margin-top:24px;padding:16px 18px;background:var(--paper);border:1px solid var(--line);border-radius:3px;">
                <div class="cz-result-label" style="margin-bottom:12px;">Ceilings for this order value</div>
                <div class="cz-ceiling-grid">
                    <div class="cz-ceiling ceil-sage">
                        <div class="cz-ceiling-label">Ambassador</div>
                        <div class="cz-ceiling-dollar">${result['ceilings']['ambassador']['gift_card']:,} <span class="cz-ceiling-secondary">/ ${result['ceilings']['ambassador']['dollar']:,}</span></div>
                        <div class="cz-ceiling-pct">{result['ceilings']['ambassador']['pct']}% max · GC / refund</div>
                    </div>
                    <div class="cz-ceiling ceil-amber">
                        <div class="cz-ceiling-label">TL or Mgr OK</div>
                        <div class="cz-ceiling-dollar">${result['ceilings']['mgr']['gift_card']:,} <span class="cz-ceiling-secondary">/ ${result['ceilings']['mgr']['dollar']:,}</span></div>
                        <div class="cz-ceiling-pct">{result['ceilings']['mgr']['pct']}% max · verbal OK</div>
                    </div>
                    <div class="cz-ceiling ceil-rust exception">
                        <div class="cz-ceiling-label">TL or Mgr Approval</div>
                        <div class="cz-ceiling-dollar">${result['ceilings']['exceptional']['gift_card']:,} <span class="cz-ceiling-secondary">/ ${result['ceilings']['exceptional']['dollar']:,}</span></div>
                        <div class="cz-ceiling-pct">{result['ceilings']['exceptional']['pct']}% max · approval needed</div>
                    </div>
                </div>
            """

            if st.session_state.order_value >= 2500:
                exc_dollar = round_to_five(0.25 * st.session_state.order_value)
                exc_gc = gift_card_amount(exc_dollar)
                ceilings_html += f"""
                <div class="cz-warning">
                    <span class="cz-warning-icon">⚠</span>
                    <div class="cz-warning-text">
                        <strong>High-value order.</strong> 25% on this order is <strong>${exc_dollar:,}</strong> refund (or <strong>${exc_gc:,}</strong> gift card). Only TL or manager can authorize this tier — formal approval required, never a goodwill default.
                    </div>
                </div>
                """

            ceilings_html += "</div>"
            render_html(ceilings_html)


# ------------------------------------------------------------
# SCENARIOS TAB — documented playbooks from CH offer guides
# ------------------------------------------------------------
with tab_scenarios:
    render_html("""
    <h2 class="font-display" style="margin:8px 0 6px 0;font-size:32px;font-weight:500;letter-spacing:-0.02em;">Documented Scenarios</h2>
    <p style="color:var(--ink-muted);margin:0 0 8px 0;font-size:15px;">
        Specific playbooks with established resolutions and macros. <strong>These override the generic calculator</strong> when the situation matches.
    </p>
    <div class="cz-info" style="margin-bottom:28px;">
        <span class="cz-info-icon">ℹ</span>
        <div>
            Most documented scenarios resolve <strong>without compensation</strong> — the resolution is education, a free hardware box, or a free defect replacement. Where a scenario specifies a fixed dollar amount (like the $150 gift card / $100 refund pairing), use the documented figure as-is — it's already calibrated for that situation and replaces the standard calculator output.
        </div>
    </div>
    """)

    # Search box
    search_query = st.text_input(
        "Search scenarios",
        placeholder="e.g., 'pilling', 'wobble', 'missing screws', 'warranty'",
        key="scenario_search",
        label_visibility="collapsed",
    ).strip().lower()

    # Render each category
    for cat_key, cat in SCENARIOS.items():
        # Filter items matching search
        if search_query:
            matched = [
                it for it in cat["items"]
                if search_query in it["title"].lower()
                or search_query in it.get("trigger", "").lower()
                or search_query in it.get("resolution", "").lower()
                or search_query in it.get("macro", "").lower()
            ]
            if not matched:
                continue
        else:
            matched = cat["items"]

        render_html(f"""
        <div style="margin-top:28px;display:flex;align-items:center;gap:10px;">
            <span style="font-size:22px;">{cat['icon']}</span>
            <h3 class="font-display" style="margin:0;font-size:24px;font-weight:500;letter-spacing:-0.01em;">{cat['label']}</h3>
        </div>
        <p style="color:var(--ink-muted);margin:4px 0 14px 0;font-size:13.5px;line-height:1.5;">{cat['blurb']}</p>
        """)

        # Build the full HTML for this category in one shot — no expanders,
        # no Streamlit widget conflicts. Uses native <details>/<summary>.
        # CRITICAL: HTML must be on a single line. Streamlit's markdown parser
        # treats indented multi-line strings as code blocks, which is why the
        # raw HTML was showing as text.

        def md_to_html(text: str) -> str:
            """Convert lightweight markdown (**bold**, [text](url)) to HTML."""
            # **bold** → <strong>bold</strong>
            text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
            # [text](url) → <a href="url">text</a>
            text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" target="_blank" style="color:var(--accent);">\1</a>', text)
            # newlines → <br>
            text = text.replace("\n\n", "<br><br>").replace("\n", "<br>")
            return text

        items_html = ""
        for item in matched:
            macro_chip = (
                f'<span class="cz-badge cz-badge-amber" style="margin:0 0 0 10px;font-size:10px;padding:3px 9px;vertical-align:middle;">Macro · {item["macro"]}</span>'
                if item["macro"] != "—" else ""
            )
            comp_text = item["compensation"]
            if comp_text.startswith("None") or comp_text.startswith("—"):
                comp_color = "sage"
            elif "Free" in comp_text or "$" in comp_text:
                comp_color = "rust"
            else:
                comp_color = "amber"

            title_html      = md_to_html(item["title"])
            trigger_html    = md_to_html(item["trigger"])
            resolution_html = md_to_html(item["resolution"])
            comp_html       = md_to_html(comp_text)

            # Single-line HTML — no leading whitespace, no line breaks between tags
            items_html += (
                f'<details class="cz-scenario">'
                f'<summary class="cz-scenario-summary">'
                f'<span class="cz-scenario-chevron">›</span>'
                f'<span class="cz-scenario-title">{title_html}</span>'
                f'{macro_chip}'
                f'</summary>'
                f'<div class="cz-scenario-body">'
                f'<div class="cz-scenario-label">When to use</div>'
                f'<div class="cz-scenario-text">{trigger_html}</div>'
                f'<div class="cz-scenario-label">Resolution</div>'
                f'<div class="cz-scenario-text">{resolution_html}</div>'
                f'<div class="cz-scenario-label">Compensation</div>'
                f'<div class="cz-comp-box cz-comp-{comp_color}">{comp_html}</div>'
                f'</div>'
                f'</details>'
            )

        render_html(items_html)


# ------------------------------------------------------------
# REFERENCE TAB
# ------------------------------------------------------------
with tab_reference:
    render_html("""
    <h2 class="font-display" style="margin:8px 0 6px 0;font-size:32px;font-weight:500;letter-spacing:-0.02em;">Reference Tables</h2>
    <p style="color:var(--ink-muted);margin:0 0 28px 0;font-size:15px;">
        The revised caps, approval tiers, and effort level definitions at a glance.
    </p>
    """)

    # Caps table
    render_html('<div class="cz-section-label">Approval caps by order value</div>')
    render_html('<div class="cz-section-sub">Three tiers of authorization. Higher tiers require sign-off — see notes below the table.</div>')

    table_rows = "".join([
        f"<tr><td><strong>{t['label']}</strong></td><td class='mono'>{t['ambassador']}%</td><td class='mono'>{t['mgr']}%</td><td class='exc-cell'>25%</td></tr>"
        for t in TIERS
    ])
    render_html(f"""
    <table class="cz-table">
        <thead>
            <tr>
                <th>Order value</th>
                <th>Ambassador</th>
                <th>TL or Mgr OK</th>
                <th class="exc">TL or Mgr Approval</th>
            </tr>
        </thead>
        <tbody>{table_rows}</tbody>
    </table>
    <div style="margin-top:14px;display:grid;gap:10px;">
        <div class="cz-tier-note cz-tier-note-sage">
            <span class="cz-tier-note-label">Ambassador</span>
            <span>Self-serve. No sign-off needed. Quote directly to the customer.</span>
        </div>
        <div class="cz-tier-note cz-tier-note-amber">
            <span class="cz-tier-note-label">TL / Manager OK</span>
            <span>Verbal heads-up to a TL or manager on shift before quoting. They just need to know it's happening — no formal approval step.</span>
        </div>
        <div class="cz-tier-note cz-tier-note-rust">
            <span class="cz-tier-note-label">TL / Manager Approval</span>
            <span>The 25% exceptional tier. <strong>Only a TL or manager can authorize this.</strong> Formal sign-off required before quoting — never an ambassador's call.</span>
        </div>
    </div>
    <div class="cz-info" style="margin-top:14px;">
        <span class="cz-info-icon">ℹ</span>
        <div>
            Gift cards are always preferred over cash refunds — when both are offered, the gift card amount is <strong>25% higher</strong> than the equivalent refund (e.g., $200 refund = $250 gift card).
        </div>
    </div>
    """)

    # Effort definitions
    render_html('<div class="cz-section-label" style="margin-top:36px;">Customer effort definitions</div>')
    render_html('<div class="cz-section-sub">Aligned with the Effortless Experience framework — Low / Medium / High based on number of effort drivers.</div>')

    for key, s in EFFORT.items():
        render_html(f"""
        <div class="cz-effort-row">
            <div>
                <span class="cz-badge cz-badge-{s['color']}" style="margin-top:0;">{s['label']}</span>
                <div class="cz-effort-mult">multiplier: {s['mult']}×</div>
            </div>
            <div class="cz-effort-desc">{s['desc']}</div>
        </div>
        """)
