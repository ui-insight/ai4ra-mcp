"""Offline checks: every server mounts, lists the tools it promises, and the
University of Idaho parsers read the page shapes they were written for."""

from pathlib import Path

import pytest
from starlette.testclient import TestClient

from ai4ra_mcp.app import SERVERS, UNLISTED, build_app
from ai4ra_mcp.common.given import given_of
from ai4ra_mcp.common.skills import load_catalog
from ai4ra_mcp.servers.lakehouse import server as lakehouse
from ai4ra_mcp.servers.s2s import server as s2s
from ai4ra_mcp.servers.uidaho import server as uidaho

EXPECTED_TOOLS = {
    "ecfr": {"ecfr_guide", "ecfr_regulatory_index", "ecfr_search", "ecfr_list_titles", "ecfr_list_agencies",
             "ecfr_get_title_versions", "ecfr_get_regulation", "ecfr_get_title_structure", "ecfr_compare_regulations"},
    "grants": {"grants_guide", "grants_gov_search", "grants_gov_opportunity"},
    "pappg": {"pappg_index", "pappg_chapters", "pappg_outline", "pappg_section", "pappg_search"},
    "nihgps": {"nihgps_index", "nihgps_toc", "nihgps_section", "nihgps_search"},
    "nihguide": {"nihguide_index", "nihguide_search", "nihguide_notice", "nihguide_weekly"},
    "uidaho": {"uidaho_guide", "uidaho_guidance_index", "uidaho_guidance_search", "uidaho_guidance_get", "uidaho_rates", "uidaho_salaries"},
    "classes": {"classes_index", "classes_terms", "classes_search", "classes_section", "classes_catalog", "classes_course"},
    "directory": {"directory_index", "directory_search", "directory_person", "directory_departments"},
    "events": {"events_index", "events_search", "events_closures", "events_event", "events_calendars"},
    "campusmap": {"campusmap_index", "campusmap_categories", "campusmap_search", "campusmap_near", "campusmap_place"},
    "osm": {"osm_index", "osm_geocode", "osm_route"},
    "weather": {"weather_index", "weather_forecast", "weather_now", "weather_alerts", "weather_office"},
    "wolfram": {"wolfram_index", "wolfram_ask", "wolfram_answer"},
    "costs": {"costs_index", "costs_tuition", "costs_attendance", "costs_deadlines", "costs_insurance"},
    "library": {"library_index", "library_search", "library_record"},
    "wikidata": {"wikidata_index", "wikidata_search", "wikidata_entity", "wikidata_sparql"},
    "perseus": {"perseus_index", "perseus_library", "perseus_passage", "perseus_search"},
    "nihdates": {"nihdates_index", "nihdates_due", "nihdates_cycles", "nihdates_salary_cap"},
    "usda": {"usda_index", "usda_terms_documents", "usda_terms_contents", "usda_terms_section", "usda_terms_search", "usda_terms_for_award"},
    "omb": {"omb_index", "omb_memoranda", "omb_memorandum"},
    "ncura": {"ncura_index", "ncura_events", "ncura_event", "ncura_program"},
    "lakehouse": {"lakehouse_guide", "lakehouse_index", "lakehouse_streams", "lakehouse_schema", "lakehouse_query", "lakehouse_files", "lakehouse_file", "lakehouse_sql_catalog", "lakehouse_sql"},
    "general": {"general_guide", "fetch_document", "web_search"},
    "github": {"github_guide"},   # the two GitHub skills; their tools are GitHub's own server's
    "groupsio": {"groupsio_index", "groupsio_groups", "groupsio_search", "groupsio_topics", "groupsio_topic", "groupsio_message", "groupsio_wiki", "groupsio_files", "groupsio_events"},
    "ai4ra": {"ai4ra_guide"},   # skills and guides only
    "udm": {"udm_index", "udm_schema", "udm_guide"},
    "nih": {"nih_guide", "nih_index", "nih_projects_search", "nih_project", "nih_publications"},
    "nsf": {"nsf_index", "nsf_awards_search", "nsf_award", "nsf_award_outcomes"},
    "sam": {"sam_guide", "sam_index", "sam_entity", "sam_exclusions_search", "sam_assistance_listing", "sam_assistance_listings_search"},
    "usaspending": {"usaspending_index", "usaspending_recipients", "usaspending_recipient", "usaspending_awards_search", "usaspending_subawards_search", "usaspending_award"},
    "fac": {"fac_index", "fac_audits_search", "fac_findings", "fac_federal_awards"},
    "fedreg": {"federal_register_index", "federal_register_search", "federal_register_document", "federal_register_executive_order", "federal_register_agencies"},
    "regulations": {"regulations_gov_index", "regulations_gov_documents_search", "regulations_gov_document", "regulations_gov_docket", "regulations_gov_comments_search"},
    "govinfo": {"govinfo_index", "govinfo_collections", "govinfo_search", "govinfo_package", "govinfo_text"},
    "congress": {"congress_index", "congress_bill", "congress_bill_actions", "congress_bills", "congress_laws", "congress_members"},
    "idstat": {"idstat_index", "idstat_titles", "idstat_chapters", "idstat_sections", "idstat_section", "idstat_search"},
    "csl": {"csl_index", "csl_search", "csl_sources"},
    "oig": {"oig_leie_index", "oig_leie_search", "oig_leie_status"},
    "openpayments": {"openpayments_index", "openpayments_recipients", "openpayments_payments", "openpayments_summary"},
    "propublica": {"propublica_nonprofit_index", "propublica_nonprofit_search", "propublica_nonprofit_organization"},
    "ror": {"ror_index", "ror_search", "ror_organization"},
    "scorecard": {"scorecard_index", "scorecard_search", "scorecard_school"},
    "perdiem": {"gsa_perdiem_index", "gsa_perdiem_rates", "gsa_perdiem_mie_breakdown"},
    "bls": {"bls_index", "bls_series", "bls_common_series"},
    "openalex": {"openalex_index", "openalex_works_search", "openalex_works_group", "openalex_work", "openalex_citations", "openalex_authors_search", "openalex_institutions_search", "openalex_funders_search"},
    "pubmed": {"pubmed_index", "pubmed_search", "pubmed_summary", "pubmed_article", "pmc_id_convert"},
    "icite": {"icite_index", "icite_metrics", "icite_links"},
    "treasury": {"treasury_index", "treasury_currencies", "treasury_rates", "treasury_convert"},
    "crossref": {"crossref_index", "crossref_works_search", "crossref_work", "crossref_updates", "crossref_funders_search"},
    "datacite": {"datacite_index", "datacite_search", "datacite_doi"},
    "re3data": {"re3data_index", "re3data_search", "re3data_repository"},
    "orcid": {"orcid_index", "orcid_search", "orcid_record"},
    "osti": {"osti_index", "osti_search", "osti_record"},
    "clinicaltrials": {"clinicaltrials_index", "clinicaltrials_search", "clinicaltrials_study"},
    "s2s": {"s2s_index", "s2s_check", "s2s_opportunity", "s2s_validate_package", "s2s_submissions", "s2s_application_info"} | ({"s2s_submit"} if s2s.WRITES_ON else set()),
}


@pytest.mark.parametrize("name", list(EXPECTED_TOOLS))
async def test_server_lists_its_tools(name):
    tools = {t.name for t in await SERVERS[name].list_tools()}
    assert tools == EXPECTED_TOOLS[name]


@pytest.mark.parametrize("name", list(EXPECTED_TOOLS))
async def test_given_names_a_tool_s_argument_and_a_listing_tool_on_the_same_server(name):
    """The index's `given` (#40): every tool and argument it names exists in that tool's input schema, and the tool it
    names as listing the values exists on the same server, so a client can hold a call whose identifier the conversation
    never gave until the listing tool has run."""
    tools = {t.name: t for t in await SERVERS[name].list_tools()}
    for tool, args in given_of(SERVERS[name]).items():
        assert tool in tools, (name, tool)
        assert args, (name, tool)
        for arg, lister in args.items():
            assert arg in tools[tool].input_schema["properties"], (name, tool, arg)
            assert lister in tools, (name, tool, arg, lister)


async def test_the_first_wave_of_given_is_the_classes_server_s():
    assert given_of(SERVERS["classes"]) == {
        "classes_search": {"term": "classes_terms"},
        "classes_section": {"term": "classes_terms", "crn": "classes_search"},
        "classes_catalog": {"term": "classes_terms"},
        "classes_course": {"term": "classes_terms"},
    }
    assert given_of(SERVERS["general"]) == {} and given_of(SERVERS["ai4ra"]) == {}


@pytest.mark.parametrize("name", list(EXPECTED_TOOLS))
async def test_every_catalogued_skill_is_a_prompt(name):
    skills = Path(uidaho.__file__).parent.parent / name / "skills"
    slugs = {c["slug"] for c in load_catalog(skills).get("components", [])}
    prompts = {p.name for p in await SERVERS[name].list_prompts()}
    assert prompts == slugs


@pytest.mark.parametrize("name", list(EXPECTED_TOOLS))
async def test_a_prompt_s_arguments_are_the_ones_its_catalog_entry_declares(name):
    """A skill that takes something short from its caller declares it (contracts.input.arguments) and a client that
    shows a prompt as a form asks for it; a value given follows the text under its name. Every argument is optional,
    so a prompt fetched with none is the skill's text as the guide tool and the static file serve it; a guide, which
    is reference a caller reads as data, takes none (#28, #29)."""
    from ai4ra_mcp.common.skills import guide_get, prompt_arguments
    skills = Path(uidaho.__file__).parent.parent / name / "skills"
    listed = {p.name: p for p in await SERVERS[name].list_prompts()}
    for c in load_catalog(skills).get("components", []):
        declared = prompt_arguments(c)
        assert [(a.name, a.description, a.required) for a in listed[c["slug"]].arguments or []] == [(a["name"], a["description"], False) for a in declared], c["slug"]
        assert all(a["description"] and a["required"] is False for a in declared), c["slug"]
        if c.get("category") == "guide":
            assert not declared, c["slug"]
        text = guide_get(skills, c["slug"])["guide"]
        assert (await SERVERS[name].get_prompt(c["slug"], None)).messages[0].content.text == text, c["slug"]
        if declared:
            given = {a["name"]: f"value of {a['name']}" for a in declared}
            filled = (await SERVERS[name].get_prompt(c["slug"], given)).messages[0].content.text
            assert filled == text + "".join(f"\n\nThe {a['name'].replace('_', ' ')}:\nvalue of {a['name']}" for a in declared), c["slug"]


async def test_the_skills_with_a_short_input_declare_it():
    took = {}
    for name in SERVERS:
        for p in await SERVERS[name].list_prompts():
            if p.arguments:
                took[f"{name}/{p.name}"] = [a.name for a in p.arguments]
    assert took == {
        "ecfr/cfr-check": ["passage", "date"], "uidaho/policy-check": ["passage"],
        "ecfr/budget-cfr-check": ["budget", "date"], "uidaho/budget-policy-check": ["budget"],
        "nih/funding-history": ["person", "institution", "years", "sponsor"], "sam/subrecipient-check": ["entity", "award"],
        "grants/funding-opportunity-finder": ["topic", "constraints"], "lakehouse/lakehouse-answer": ["question"],
        "uidaho/uidaho-lookup": ["question", "location"], "uidaho/uidaho-rates": ["location", "type"], "uidaho/feature-prd-interview": ["feature"],
        "github/actions-check": ["repository", "branch", "pull_request", "workflow", "run"], "github/code-change": ["repository", "change"],
        "ai4ra/sponsor-doc-defaults-udm": ["sponsor", "division"],
    }


def test_app_mounts_every_server_and_its_skills():
    with TestClient(build_app()) as client:
        index = client.get("/").json()
        assert index["v"] == 1
        assert index["description"].startswith("ai4ra-mcp:") and "SearXNG metasearch" in index["description"] and index["readme"] == "README.md"
        readme = client.get("/README.md")
        assert readme.status_code == 200 and readme.headers["content-type"].startswith("text/markdown") and readme.text.startswith("# ai4ra-mcp")
        assert [s["name"] for s in index["servers"]] == [n for n in SERVERS if n not in UNLISTED]
        by = {s["name"]: s for s in index["servers"]}
        assert by["sam"]["key"]["required"] is True and by["sam"]["key"]["hint"]
        assert by["ecfr"]["key"] is None and by["ecfr"]["label"] == "eCFR"
        assert by["csl"]["key"]["required"] is True and by["bls"]["key"]["required"] is False and by["fedreg"]["key"] is None
        assert by["nih"]["skills_base"] == "nih/skills/" and by["nih"]["mcp"] == "nih/mcp" and by["nih"]["web"].endswith("/nih/skills/")
        assert by["classes"]["given"]["classes_section"] == {"term": "classes_terms", "crn": "classes_search"}
        # institution (#38): the three Idaho servers name Idaho, the GitHub skills server names GitHub, every other server carries null.
        assert {s["name"] for s in index["servers"] if s["institution"] == "University of Idaho"} == {"uidaho", "classes", "directory", "events", "campusmap", "costs", "library", *lakehouse.SERVERS}
        assert by["github"]["institution"] == "GitHub" and by["uidaho"]["label"] == "UI guidance"
        assert all(s["institution"] is None for s in index["servers"] if s["name"] not in ("uidaho", "classes", "directory", "events", "campusmap", "costs", "library", "github", *lakehouse.SERVERS))
        assert all(s["given"] == given_of(SERVERS[s["name"]]) for s in index["servers"])
        for s in index["servers"]:
            assert client.get("/" + s["skills"]).status_code == 200
        r = client.post("/grants/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
                        headers={"Accept": "application/json, text/event-stream"})
        assert r.status_code == 200
        assert {t["name"] for t in r.json()["result"]["tools"]} == EXPECTED_TOOLS["grants"]


def test_app_answers_cors_preflight():
    with TestClient(build_app(["ecfr"])) as client:
        r = client.options("/ecfr/mcp", headers={"Origin": "https://pane.example.edu", "Access-Control-Request-Method": "POST",
                                                  "Access-Control-Request-Headers": "content-type,authorization"})
        assert r.status_code == 200
        assert r.headers["access-control-allow-origin"] == "*"


APM_LANDING = "Policies\n\nAPM\n\n#### APM\n\nChapter 01: Legal Affairs\n\nChapter 45: Research Office\n\nChapter 45: Research Office\n\nDeleted APM Policies\n"
APM_CHAPTER = ("# Chapter 45: Research Office\n\n## Chapter Index\n\n45.01 - Animal Care and Use\n\n45.06 - Allowable and Unallowable Sponsored Project Expenditures\n\n"
               "#### APM\n\nChapter 01: Legal Affairs\n")
FSH_CHAPTER = "Chapter 5: Research Policies\n\n## Chapter Index\n\n5100 - General Research Policy\n\n5600 - Financial Disclosure Policy\n\n## FSH\n\nChapter 1: History\n"
APM_POLICY = ("# 45.06 - Allowable and Unallowable Sponsored Project Expenditures\n\nHome/\n\n## Owner:\n\nPosition: Office of Sponsored Programs Director\n\n"
              "Email: osp@uidaho.edu\n\nLast updated: September 19, 2024\n\nA. Purpose. The purpose of this policy is to ensure...\n\nB. Scope.\n\n#### APM\n\nChapter 01: Legal Affairs\n")


def test_parse_chapters_dedupes_and_builds_urls():
    chapters = uidaho.parse_chapters("APM", APM_LANDING)
    assert [c["chapter"] for c in chapters] == ["01", "45"]
    assert chapters[1]["url"] == "https://www.uidaho.edu/policies/apm/45"


def test_parse_policies_for_both_sources():
    apm = uidaho.parse_policies("APM", "45", APM_CHAPTER)
    assert [p["policy"] for p in apm] == ["APM 45.01", "APM 45.06"]
    assert apm[1]["url"] == "https://www.uidaho.edu/policies/apm/45/06"
    fsh = uidaho.parse_policies("FSH", "5", FSH_CHAPTER)
    assert [p["policy"] for p in fsh] == ["FSH 5100", "FSH 5600"]
    assert fsh[0]["url"] == "https://www.uidaho.edu/policies/fsh/5/5100"


def test_parse_policy_page_reads_header_and_stops_at_nav():
    page = uidaho.parse_policy_page(APM_POLICY)
    assert page["title"].startswith("45.06 - Allowable")
    assert page["owner"] == {"position": "Office of Sponsored Programs Director", "email": "osp@uidaho.edu"}
    assert page["last_updated"] == "September 19, 2024"
    assert page["text"].startswith("A. Purpose.") and page["text"].endswith("B. Scope.")


@pytest.mark.parametrize("ref,expected", [
    ("APM 45.06", ("APM", "45", "06")), ("45.06", ("APM", "45", "06")), ("fsh 5100", ("FSH", "5", "5100")),
    ("5100", ("FSH", "5", "5100")), ("APM 5100", None), ("cost sharing", None),
])
def test_parse_policy_ref(ref, expected):
    assert uidaho.parse_policy_ref(ref) == expected



async def test_fringe_rates_return_only_their_section(monkeypatch):
    page = "Budget and Planning Office\n\nskip to main content\n\n## Budget books\n\nFY2027 Budget books\n\n## Consolidated fringe rates by fiscal year\n\nFY2026\n\nFaculty Rate (includes summer session): 29.5%\n\nStaff Rate: 36.7%\n\n## Contact information\n\nTrina Bower\n"

    async def fake(url, offset=0, max_chars=12000):
        return {"url": url, "kind": "html", "title": "Budget and Planning Office", "total_chars": len(page), "offset": 0, "returned_chars": len(page), "truncated": False, "text": page}

    monkeypatch.setattr(uidaho._fetch, "fetch_document", fake)
    out = await uidaho.uidaho_rates("fringe")
    assert out["text"].startswith("## Consolidated fringe rates by fiscal year")
    assert "Staff Rate: 36.7%" in out["text"] and "Budget books" not in out["text"] and "Trina" not in out["text"]
    assert out["truncated"] is False and out["trimmed_to"]


def test_rate_agreement_link_is_the_one_the_page_labels():
    page = ('<a href="https://content-hub.uidaho.edu/api/public/content/aaa?v=1">July 14, 2026, meeting minutes</a>'
            '<a href="https://content-hub.uidaho.edu/api/public/content/bbb?v=2&amp;x=1"><span>Current Indirect Rate Agreement (PDF)</span></a>')
    assert uidaho.pick_agreement_link(page) == "https://content-hub.uidaho.edu/api/public/content/bbb?v=2&x=1"
    assert uidaho.pick_agreement_link("<a href=\"https://x/y\">Rate Agreement</a>") is None



def test_an_unlisted_server_is_mounted_but_not_in_the_index():
    assert "s2s" in UNLISTED
    with TestClient(build_app()) as client:
        names = {e["name"] for e in client.get("/").json()["servers"]}
        assert not names & UNLISTED and "usda" in names
        assert client.post("/s2s/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                           headers={"Accept": "application/json, text/event-stream"}).status_code == 200
