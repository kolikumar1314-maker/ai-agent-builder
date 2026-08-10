from datetime import datetime
from urllib.parse import urlparse, urljoin
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
load_dotenv()
import os


# ==========================================
# BASIC CALCULATOR
# ==========================================

def calculator(expression: str) -> str:
    """
    Calculate a basic mathematical expression.
    """

    try:

        allowed_characters = "0123456789+-*/(). "

        if not all(char in allowed_characters for char in expression):
            return "Invalid mathematical expression."

        result = eval(expression)

        return str(result)

    except Exception:

        return "Could not calculate the expression."


# ==========================================
# CURRENT TIME
# ==========================================

def get_current_time() -> str:
    """
    Get the current date and time.
    """

    return datetime.now().strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )


# ==========================================
# BASIC SEO AUDIT
# ==========================================

def seo_audit(url: str) -> str:
    """
    Perform a basic SEO audit of a website.
    READ-ONLY.
    """

    try:

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        title_tag = soup.find("title")

        title = (
            title_tag.get_text(strip=True)
            if title_tag
            else "Missing"
        )

        meta = soup.find(
            "meta",
            attrs={
                "name": "description"
            }
        )

        meta_description = (
            meta.get("content", "").strip()
            if meta
            else "Missing"
        )

        h1_count = len(
            soup.find_all("h1")
        )

        h2_count = len(
            soup.find_all("h2")
        )

        h3_count = len(
            soup.find_all("h3")
        )

        canonical = soup.find(
            "link",
            attrs={
                "rel": "canonical"
            }
        )

        canonical_url = (
            canonical.get(
                "href",
                "Missing"
            )
            if canonical
            else "Missing"
        )

        images = soup.find_all("img")

        images_without_alt = [
            img
            for img in images
            if not img.get("alt")
        ]

        missing_alt_images = []

        for img in images_without_alt:

            src = img.get(
                "src",
                "Unknown"
            )

            missing_alt_images.append(src)

        text = soup.get_text(
            " ",
            strip=True
        )

        word_count = len(
            text.split()
        )

        links = soup.find_all(
            "a",
            href=True
        )

        internal_links = []
        external_links = []

        base_domain = urlparse(
            url
        ).netloc.replace(
            "www.",
            ""
        )

        for link in links:

            href = link.get(
                "href",
                ""
            )

            link_domain = urlparse(
                href
            ).netloc.replace(
                "www.",
                ""
            )

            if (
                href.startswith("/")
                or link_domain == base_domain
            ):

                internal_links.append(href)

            elif href.startswith("http"):

                external_links.append(href)

        robots_meta = soup.find(
            "meta",
            attrs={
                "name": "robots"
            }
        )

        robots_directive = (
            robots_meta.get(
                "content",
                ""
            ).strip()
            if robots_meta
            else "Not specified"
        )

        viewport = soup.find(
            "meta",
            attrs={
                "name": "viewport"
            }
        )

        viewport_status = (
            "Present"
            if viewport
            else "Missing"
        )

        score = 0

        if title != "Missing":
            score += 15

        if meta_description != "Missing":
            score += 15

        if h1_count == 1:
            score += 15

        elif h1_count > 1:
            score += 8

        if h2_count >= 1:
            score += 10

        if canonical_url != "Missing":
            score += 10

        if len(images) > 0:

            if len(images_without_alt) == 0:
                score += 15

            elif len(images_without_alt) < len(images):
                score += 8

        if word_count >= 300:
            score += 20

        elif word_count >= 150:
            score += 10

        report = f"""
SEO AUDIT REPORT
==============================

SEO SCORE:
{score}/100

SEO STATUS:
{"Excellent" if score >= 90 else "Good" if score >= 75 else "Needs Improvement" if score >= 50 else "Poor"}

PRIORITY ISSUES:
"""

        if (
            title == "Missing"
            or len(title) < 30
            or len(title) > 60
        ):

            report += """
1. PAGE TITLE
Priority: HIGH
Issue: Page title needs optimization.
Fix: Create a relevant 50-60 character title containing the primary keyword.
"""

        if (
            meta_description == "Missing"
            or len(meta_description) < 120
            or len(meta_description) > 160
        ):

            report += """
2. META DESCRIPTION
Priority: HIGH
Issue: Meta description needs optimization.
Fix: Create a relevant 150-160 character meta description.
"""

        if h1_count != 1:

            report += f"""
3. H1 STRUCTURE
Priority: HIGH
Issue: Found {h1_count} H1 tags. Ideally use one primary H1.
Fix: Keep one main H1 and convert unnecessary H1 headings to H2/H3.
"""

        if len(images_without_alt) > 0:

            report += f"""
4. IMAGE ALT TEXT
Priority: MEDIUM
Issue: {len(images_without_alt)} images are missing ALT text.
Fix: Add descriptive ALT text to relevant images.
"""

        if word_count < 500:

            report += """
5. CONTENT
Priority: MEDIUM
Issue: Page has relatively limited textual content.
Fix: Add useful, relevant content covering user search intent.
"""

        report += f"""
URL:
{url}

HTTP Status:
{response.status_code}

Page Title:
{title}

Title Length:
{len(title)} characters

Meta Description:
{meta_description}

Meta Description Length:
{len(meta_description)} characters

H1 Count:
{h1_count}

H2 Count:
{h2_count}

H3 Count:
{h3_count}

Canonical:
{canonical_url}

Total Images:
{len(images)}

Images Without ALT:
{len(images_without_alt)}

Approximate Word Count:
{word_count}

Internal Links:
{len(internal_links)}

External Links:
{len(external_links)}

Robots Meta:
{robots_directive}

Viewport:
{viewport_status}
"""

        return report

    except Exception as error:

        return f"SEO audit failed: {error}"


# ==========================================
# WORDPRESS CONNECTION TEST
# STEP 37
# ==========================================

def wordpress_connection_test(url: str) -> str:
    """
    Test whether a WordPress REST API is accessible.
    READ-ONLY.
    """

    try:

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        url = url.rstrip("/")

        api_url = url + "/wp-json/wp/v2"

        response = requests.get(
            api_url,
            timeout=15,
            headers={
                "User-Agent": "AI-Agent-Builder/1.0"
            }
        )

        if response.status_code == 200:

            return f"""
WORDPRESS CONNECTION TEST
==============================

Website:
{url}

WordPress REST API:
Accessible

HTTP Status:
{response.status_code}

Status:
SUCCESS

The website appears to expose the WordPress REST API.

No changes were made to the website.
"""

        elif response.status_code == 401:

            return f"""
WORDPRESS CONNECTION TEST
==============================

Website:
{url}

Status:
Authentication Required

HTTP Status:
401

The WordPress REST API is available, but authentication
will be required before protected actions can be performed.

No changes were made to the website.
"""

        elif response.status_code == 403:

            return f"""
WORDPRESS CONNECTION TEST
==============================

Website:
{url}

Status:
Access Forbidden

HTTP Status:
403

The REST API exists but access is currently blocked.

No changes were made to the website.
"""

        elif response.status_code == 404:

            return f"""
WORDPRESS CONNECTION TEST
==============================

Website:
{url}

Status:
REST API Not Found

HTTP Status:
404

The website may not be using WordPress or the REST API
may be disabled.

No changes were made to the website.
"""

        else:

            return f"""
WORDPRESS CONNECTION TEST
==============================

Website:
{url}

HTTP Status:
{response.status_code}

Status:
Unable to confirm WordPress REST API access.

No changes were made to the website.
"""

    except requests.exceptions.Timeout:

        return """
WORDPRESS CONNECTION TEST

ERROR:
Website request timed out.

No changes were made to the website.
"""

    except requests.exceptions.RequestException as error:

        return f"""
WORDPRESS CONNECTION TEST

ERROR:
{error}

No changes were made to the website.
"""

    except Exception as error:

        return f"""
WORDPRESS CONNECTION TEST

Unexpected Error:
{error}

No changes were made to the website.
"""


# ==========================================
# WORDPRESS SITE DATA
# STEP 38
# ==========================================

def wordpress_get_site_data(url: str) -> str:
    """
    Fetch basic read-only WordPress REST API information.
    """

    try:

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        base_url = url.rstrip("/")

        api_url = base_url + "/wp-json/wp/v2/"

        response = requests.get(
            api_url,
            timeout=15,
            headers={
                "User-Agent": "AI-Agent-Builder/1.0"
            }
        )

        if response.status_code != 200:

            return f"""
WORDPRESS SITE DATA
==============================

Website:
{base_url}

REST API:
Not Accessible

HTTP Status:
{response.status_code}

Status:
FAILED
"""

        data = response.json()

        available_routes = list(
            data.keys()
        )

        return f"""
WORDPRESS SITE DATA
==============================

Website:
{base_url}

REST API:
Accessible

HTTP Status:
{response.status_code}

Available REST API Data:
{", ".join(available_routes[:20])}

Status:
SUCCESS

Mode:
READ-ONLY

No changes were made to the website.
"""

    except Exception as error:

        return f"""
WORDPRESS SITE DATA

Status:
FAILED

Error:
{error}
"""


# ==========================================
# WORDPRESS SEO ANALYZER
# STEP 40
# ==========================================

def wordpress_seo_analyzer(url: str) -> str:
    """
    Perform detailed read-only SEO analysis.

    The tool checks:
    - Title
    - Meta description
    - H1
    - H2/H3
    - Images ALT
    - Canonical
    - Viewport
    - Robots
    - Content
    - Internal links
    - External links
    - HTTPS
    - Open Graph
    - Schema
    - Sitemap
    """

    try:

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        url = url.rstrip("/")

        response = requests.get(
            url,
            timeout=20,
            headers={
                "User-Agent": "AI-Agent-Builder/1.0"
            }
        )

        if response.status_code != 200:

            return f"""
WORDPRESS SEO ANALYSIS
==============================

Website:
{url}

HTTP Status:
{response.status_code}

Status:
FAILED

Unable to analyze the website.
"""

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        issues = []

        # ==========================================
        # TITLE
        # ==========================================

        title_tag = soup.find("title")

        title = (
            title_tag.get_text(strip=True)
            if title_tag
            else ""
        )

        if not title:

            issues.append({
                "issue": "Missing Page Title",
                "details": "No title tag was detected.",
                "fix": "Add a relevant SEO title around 50-60 characters.",
                "priority": "HIGH"
            })

        elif len(title) < 30:

            issues.append({
                "issue": "Page Title Too Short",
                "details": f"Current title is {len(title)} characters.",
                "fix": "Create a more descriptive title around 50-60 characters.",
                "priority": "HIGH"
            })

        elif len(title) > 60:

            issues.append({
                "issue": "Page Title Too Long",
                "details": f"Current title is {len(title)} characters.",
                "fix": "Shorten the title to approximately 50-60 characters.",
                "priority": "MEDIUM"
            })


        # ==========================================
        # META DESCRIPTION
        # ==========================================

        meta = soup.find(
            "meta",
            attrs={
                "name": "description"
            }
        )

        meta_description = ""

        if meta:

            meta_description = meta.get(
                "content",
                ""
            ).strip()

        if not meta_description:

            issues.append({
                "issue": "Missing Meta Description",
                "details": "No meta description was detected.",
                "fix": "Add a relevant meta description around 150-160 characters.",
                "priority": "HIGH"
            })

        elif len(meta_description) < 120:

            issues.append({
                "issue": "Meta Description Too Short",
                "details": f"Meta description is {len(meta_description)} characters.",
                "fix": "Expand the description with useful page information.",
                "priority": "MEDIUM"
            })

        elif len(meta_description) > 160:

            issues.append({
                "issue": "Meta Description Too Long",
                "details": f"Meta description is {len(meta_description)} characters.",
                "fix": "Shorten the description to approximately 150-160 characters.",
                "priority": "MEDIUM"
            })


        # ==========================================
        # H1
        # ==========================================

        h1_tags = soup.find_all("h1")

        h1_count = len(h1_tags)

        if h1_count == 0:

            issues.append({
                "issue": "Missing H1",
                "details": "No H1 heading was detected.",
                "fix": "Add one clear primary H1 describing the page.",
                "priority": "HIGH"
            })

        elif h1_count > 1:

            issues.append({
                "issue": "Multiple H1 Headings",
                "details": f"{h1_count} H1 headings were detected.",
                "fix": "Keep one primary H1 and convert unnecessary H1 headings to H2/H3.",
                "priority": "HIGH"
            })


        # ==========================================
        # H2 / H3
        # ==========================================

        h2_count = len(
            soup.find_all("h2")
        )

        h3_count = len(
            soup.find_all("h3")
        )

        if h2_count == 0:

            issues.append({
                "issue": "No H2 Headings",
                "details": "No H2 headings were detected.",
                "fix": "Use relevant H2 headings to structure important sections.",
                "priority": "LOW"
            })


        # ==========================================
        # IMAGE ALT
        # ==========================================

        images = soup.find_all("img")

        missing_alt = []

        for image in images:

            alt = image.get(
                "alt",
                ""
            ).strip()

            if not alt:

                src = image.get(
                    "src",
                    "Unknown"
                )

                missing_alt.append(src)

        if missing_alt:

            issues.append({
                "issue": "Images Missing ALT Text",
                "details": f"{len(missing_alt)} images have no ALT text.",
                "fix": "Add descriptive ALT text to relevant images.",
                "priority": "MEDIUM"
            })


        # ==========================================
        # CANONICAL
        # ==========================================

        canonical = soup.find(
            "link",
            attrs={
                "rel": "canonical"
            }
        )

        canonical_url = ""

        if canonical:

            canonical_url = canonical.get(
                "href",
                ""
            ).strip()

        if not canonical_url:

            issues.append({
                "issue": "Missing Canonical Tag",
                "details": "No canonical URL was detected.",
                "fix": "Add the correct canonical URL.",
                "priority": "MEDIUM"
            })


        # ==========================================
        # ROBOTS
        # ==========================================

        robots = soup.find(
            "meta",
            attrs={
                "name": "robots"
            }
        )

        robots_content = ""

        if robots:

            robots_content = robots.get(
                "content",
                ""
            ).strip()

        if (
            robots_content
            and "noindex" in robots_content.lower()
        ):

            issues.append({
                "issue": "Page Contains NOINDEX",
                "details": f"Robots directive: {robots_content}",
                "fix": "Review whether this page should be indexed.",
                "priority": "HIGH"
            })


        # ==========================================
        # VIEWPORT
        # ==========================================

        viewport = soup.find(
            "meta",
            attrs={
                "name": "viewport"
            }
        )

        if not viewport:

            issues.append({
                "issue": "Missing Viewport Meta Tag",
                "details": "Viewport meta tag was not detected.",
                "fix": "Add a responsive viewport meta tag.",
                "priority": "MEDIUM"
            })


        # ==========================================
        # CONTENT
        # ==========================================

        page_text = soup.get_text(
            " ",
            strip=True
        )

        word_count = len(
            page_text.split()
        )

        if word_count < 300:

            issues.append({
                "issue": "Limited Page Content",
                "details": f"Approximately {word_count} words detected.",
                "fix": "Add useful content that satisfies search intent.",
                "priority": "MEDIUM"
            })


        # ==========================================
        # INTERNAL / EXTERNAL LINKS
        # ==========================================

        links = soup.find_all(
            "a",
            href=True
        )

        base_domain = urlparse(
            url
        ).netloc.replace(
            "www.",
            ""
        )

        internal_links = []
        external_links = []

        for link in links:

            href = link.get(
                "href",
                ""
            ).strip()

            absolute_url = urljoin(
                url,
                href
            )

            link_domain = urlparse(
                absolute_url
            ).netloc.replace(
                "www.",
                ""
            )

            if link_domain == base_domain:

                internal_links.append(
                    absolute_url
                )

            elif link_domain:

                external_links.append(
                    absolute_url
                )

        if len(internal_links) == 0:

            issues.append({
                "issue": "No Internal Links Detected",
                "details": "No internal links were detected.",
                "fix": "Add relevant internal links to important website pages.",
                "priority": "MEDIUM"
            })


        # ==========================================
        # HTTPS
        # ==========================================

        if not url.startswith("https://"):

            issues.append({
                "issue": "Website Not Using HTTPS URL",
                "details": "The analyzed URL is not using HTTPS.",
                "fix": "Use HTTPS and enforce HTTPS redirects.",
                "priority": "HIGH"
            })


        # ==========================================
        # OPEN GRAPH
        # ==========================================

        og_title = soup.find(
            "meta",
            attrs={
                "property": "og:title"
            }
        )

        og_description = soup.find(
            "meta",
            attrs={
                "property": "og:description"
            }
        )

        if not og_title:

            issues.append({
                "issue": "Missing Open Graph Title",
                "details": "og:title was not detected.",
                "fix": "Add Open Graph title metadata.",
                "priority": "LOW"
            })

        if not og_description:

            issues.append({
                "issue": "Missing Open Graph Description",
                "details": "og:description was not detected.",
                "fix": "Add Open Graph description metadata.",
                "priority": "LOW"
            })


        # ==========================================
        # SCHEMA
        # ==========================================

        schema_scripts = soup.find_all(
            "script",
            attrs={
                "type": "application/ld+json"
            }
        )

        if not schema_scripts:

            issues.append({
                "issue": "No JSON-LD Schema Detected",
                "details": "No JSON-LD structured data was detected on this page.",
                "fix": "Review the page and add appropriate Schema.org structured data.",
                "priority": "MEDIUM"
            })


        # ==========================================
        # SITEMAP
        # ==========================================

        sitemap_url = url + "/sitemap_index.xml"

        try:

            sitemap_response = requests.get(
                sitemap_url,
                timeout=10,
                headers={
                    "User-Agent": "AI-Agent-Builder/1.0"
                }
            )

            sitemap_status = sitemap_response.status_code

        except Exception:

            sitemap_status = "ERROR"

        if sitemap_status != 200:

            issues.append({
                "issue": "Sitemap Index Not Detected",
                "details": f"Checked {sitemap_url} and received status {sitemap_status}.",
                "fix": "Check whether the WordPress SEO plugin is generating an XML sitemap.",
                "priority": "MEDIUM"
            })


        # ==========================================
        # REPORT
        # ==========================================

        report = f"""
WORDPRESS SEO ISSUE ANALYSIS
==============================

Website:
{url}

HTTP Status:
{response.status_code}

Mode:
READ-ONLY

No website changes were made.

PAGE INFORMATION
==============================

Page Title:
{title if title else "Missing"}

Title Length:
{len(title)} characters

Meta Description:
{meta_description if meta_description else "Missing"}

Meta Description Length:
{len(meta_description)} characters

H1 Count:
{h1_count}

H2 Count:
{h2_count}

H3 Count:
{h3_count}

Canonical:
{canonical_url if canonical_url else "Missing"}

Robots:
{robots_content if robots_content else "Not specified"}

Total Images:
{len(images)}

Images Missing ALT:
{len(missing_alt)}

Approximate Word Count:
{word_count}

Internal Links:
{len(internal_links)}

External Links:
{len(external_links)}

Open Graph Title:
{"Present" if og_title else "Missing"}

Open Graph Description:
{"Present" if og_description else "Missing"}

JSON-LD Schema:
{"Present" if schema_scripts else "Missing"}

Sitemap Status:
{sitemap_status}

TOTAL ISSUES:
{len(issues)}

SEO ISSUES
==============================
"""

        if not issues:

            report += """
No basic SEO issues were detected.
"""

        else:

            for index, item in enumerate(
                issues,
                start=1
            ):

                report += f"""

ISSUE {index}
------------------------------

Problem:
{item["issue"]}

Details:
{item["details"]}

Recommended Fix:
{item["fix"]}

Priority:
{item["priority"]}
"""

        report += """

NEXT STEP
==============================

The AI Agent should now:

1. Analyze every detected issue.
2. Explain why each issue matters.
3. Create an exact recommended change.
4. Identify the WordPress action required.
5. Assign HIGH, MEDIUM or LOW priority.
6. Prepare the changes for user approval.

IMPORTANT:
No website changes have been performed.
"""

        return report

    except requests.exceptions.Timeout:

        return """
WORDPRESS SEO ANALYSIS

Status:
FAILED

Error:
Website request timed out.

No changes were made.
"""

    except requests.exceptions.RequestException as error:

        return f"""
WORDPRESS SEO ANALYSIS

Status:
FAILED

Error:
{error}

No changes were made.
"""

    except Exception as error:

        return f"""
WORDPRESS SEO ANALYSIS

Status:
FAILED

Error:
{error}

No changes were made.
"""


# ==========================================
# CREATE SEO EXCEL REPORT
# STEP 44
# ==========================================

def create_seo_excel_report(
    website,
    audit_report,
    output_file="wordpress_seo_report.xlsx"
):
    """
    Create an Excel SEO report.

    READ-ONLY.
    This function only creates a local Excel file.
    It does NOT modify the website.
    """

    try:

        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment
        from openpyxl.utils import get_column_letter

        workbook = Workbook()

        sheet = workbook.active

        sheet.title = "SEO Fix Plan"

        headers = [
            "Issue",
            "Problem",
            "Why It Matters",
            "Recommended Fix",
            "Exact Suggested Change",
            "WordPress Action",
            "Priority",
            "Status"
        ]

        for column, header in enumerate(
            headers,
            start=1
        ):

            cell = sheet.cell(
                row=1,
                column=column
            )

            cell.value = header
            cell.font = Font(
                bold=True
            )

        # ==========================================
        # SAVE RAW AUDIT
        # ==========================================

        audit_sheet = workbook.create_sheet(
            "Raw Audit"
        )

        audit_sheet["A1"] = "Website"
        audit_sheet["B1"] = website

        audit_sheet["A3"] = "Audit Report"

        audit_sheet["A4"] = audit_report

        audit_sheet["A4"].alignment = Alignment(
            wrap_text=True,
            vertical="top"
        )

        # ==========================================
        # INITIAL ISSUE EXTRACTION
        # ==========================================

        lines = audit_report.splitlines()

        issue_number = 0

        current_problem = ""
        current_details = ""
        current_fix = ""
        current_priority = ""

        for index, line in enumerate(lines):

            stripped = line.strip()

            if stripped.startswith("ISSUE "):

                issue_number += 1

                current_problem = ""
                current_details = ""
                current_fix = ""
                current_priority = ""

            elif stripped == "Problem:":

                if index + 1 < len(lines):

                    current_problem = (
                        lines[index + 1].strip()
                    )

            elif stripped == "Details:":

                if index + 1 < len(lines):

                    current_details = (
                        lines[index + 1].strip()
                    )

            elif stripped == "Recommended Fix:":

                if index + 1 < len(lines):

                    current_fix = (
                        lines[index + 1].strip()
                    )

            elif stripped == "Priority:":

                if index + 1 < len(lines):

                    current_priority = (
                        lines[index + 1].strip()
                    )

                    sheet.append([
                        issue_number,
                        current_problem,
                        current_details,
                        current_fix,
                        "AI Agent will generate exact change",
                        "AI Agent will identify WordPress action",
                        current_priority,
                        "Pending Approval"
                    ])

        # ==========================================
        # FORMATTING
        # ==========================================

        for row in sheet.iter_rows():

            for cell in row:

                cell.alignment = Alignment(
                    wrap_text=True,
                    vertical="top"
                )

        widths = {
            1: 10,
            2: 30,
            3: 45,
            4: 45,
            5: 50,
            6: 45,
            7: 15,
            8: 20
        }

        for column, width in widths.items():

            sheet.column_dimensions[
                get_column_letter(column)
            ].width = width

        sheet.freeze_panes = "A2"

        workbook.save(
            output_file
        )

        return f"""
SEO EXCEL REPORT CREATED
==============================

Website:
{website}

File:
{os.path.abspath(output_file)}

Status:
SUCCESS

The report contains the detected SEO issues,
recommended fixes and approval status.

No changes were made to the website.
"""

    except ImportError:

        return """
SEO EXCEL REPORT

ERROR:
openpyxl is not installed.

Run:

pip install openpyxl
"""

    except Exception as error:

        return f"""
SEO EXCEL REPORT

Status:
FAILED

Error:
{error}
"""


# ==========================================
# APPROVAL MESSAGE
# STEP 45
# ==========================================

def get_change_approval_message():

    return """
==========================================
WORDPRESS SEO CHANGES READY
==========================================

The SEO analysis and fix plan are complete.

An Excel report has been prepared containing:

- Detected problems
- Why each problem matters
- Recommended fixes
- Exact suggested changes
- WordPress actions
- Priority
- Current status

IMPORTANT:

No changes have been made to the website yet.

If you approve the proposed changes, the next step
will be to connect the WordPress authenticated API
and apply only the approved changes.

Do you approve these changes?

Type:

YES
or
NO
"""
# ==========================================
# CREATE SEO EXCEL REPORT
# ==========================================

def create_seo_excel_report(report_data, file_name="wordpress_seo_report.xlsx"):
    """
    Create an Excel SEO report.
    """

    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment
        from openpyxl.utils import get_column_letter

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "SEO Report"

        headers = [
            "Issue",
            "Problem",
            "Why It Matters",
            "Recommended Fix",
            "Exact Suggested Change",
            "Priority",
            "Proposed WordPress Action",
            "Status"
        ]

        for column, header in enumerate(headers, start=1):

            cell = sheet.cell(
                row=1,
                column=column,
                value=header
            )

            cell.font = Font(bold=True)

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        for row_index, item in enumerate(report_data, start=2):

            sheet.cell(
                row=row_index,
                column=1,
                value=item.get("issue", "")
            )

            sheet.cell(
                row=row_index,
                column=2,
                value=item.get("problem", "")
            )

            sheet.cell(
                row=row_index,
                column=3,
                value=item.get("why_it_matters", "")
            )

            sheet.cell(
                row=row_index,
                column=4,
                value=item.get("recommended_fix", "")
            )

            sheet.cell(
                row=row_index,
                column=5,
                value=item.get("exact_change", "")
            )

            sheet.cell(
                row=row_index,
                column=6,
                value=item.get("priority", "")
            )

            sheet.cell(
                row=row_index,
                column=7,
                value=item.get("wordpress_action", "")
            )

            sheet.cell(
                row=row_index,
                column=8,
                value="Pending Approval"
            )

        for row in sheet.iter_rows():

            for cell in row:

                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True
                )

        widths = {
            1: 25,
            2: 35,
            3: 40,
            4: 40,
            5: 45,
            6: 15,
            7: 40,
            8: 20
        }

        for column, width in widths.items():

            sheet.column_dimensions[
                get_column_letter(column)
            ].width = width

        sheet.freeze_panes = "A2"

        workbook.save(file_name)

        return file_name

    except ImportError:

        return (
            "Excel report failed. "
            "Please install openpyxl using: pip install openpyxl"
        )

    except Exception as error:

        return f"Excel report failed: {error}"

# ==========================================
# CREATE SEO EXCEL REPORT
# ==========================================

def create_seo_excel_report(report_data, file_name="wordpress_seo_report.xlsx"):
    """
    Create an Excel SEO report from AI-generated SEO issues.
    """

    try:

        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment
        from openpyxl.utils import get_column_letter

        workbook = Workbook()

        sheet = workbook.active
        sheet.title = "SEO Report"

        headers = [
            "Issue",
            "Problem",
            "Why It Matters",
            "Recommended Fix",
            "Exact Suggested Change",
            "Priority",
            "WordPress Action",
            "Status"
        ]

        # Header row
        for column, header in enumerate(headers, start=1):

            cell = sheet.cell(
                row=1,
                column=column,
                value=header
            )

            cell.font = Font(bold=True)

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        # Data rows
        for row_index, item in enumerate(report_data, start=2):

            sheet.cell(
                row=row_index,
                column=1,
                value=item.get("issue", "")
            )

            sheet.cell(
                row=row_index,
                column=2,
                value=item.get("problem", "")
            )

            sheet.cell(
                row=row_index,
                column=3,
                value=item.get("why_it_matters", "")
            )

            sheet.cell(
                row=row_index,
                column=4,
                value=item.get("recommended_fix", "")
            )

            sheet.cell(
                row=row_index,
                column=5,
                value=item.get("exact_change", "")
            )

            sheet.cell(
                row=row_index,
                column=6,
                value=item.get("priority", "")
            )

            sheet.cell(
                row=row_index,
                column=7,
                value=item.get("wordpress_action", "")
            )

            sheet.cell(
                row=row_index,
                column=8,
                value="Pending Approval"
            )

        # Text wrapping
        for row in sheet.iter_rows():

            for cell in row:

                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True
                )

        # Column widths
        widths = {
            1: 25,
            2: 40,
            3: 45,
            4: 45,
            5: 50,
            6: 15,
            7: 45,
            8: 20
        }

        for column, width in widths.items():

            sheet.column_dimensions[
                get_column_letter(column)
            ].width = width

        # Freeze header
        sheet.freeze_panes = "A2"

        # Save Excel file
        workbook.save(file_name)

        return file_name

    except Exception as error:

        return f"Excel report failed: {error}"

# ==========================================
# WORDPRESS AUTHENTICATION TEST
# STEP 45
# ==========================================

def wordpress_auth_test(url: str, username: str, app_password: str) -> str:
    """
    Test authenticated WordPress REST API access.

    Uses WordPress Application Password.
    READ-ONLY TEST.
    Does not modify the website.
    """

    try:

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        base_url = url.rstrip("/")

        app_password = app_password.replace(" ", "")

        api_url = base_url + "/wp-json/wp/v2/users/me"

        response = requests.get(
            api_url,
            auth=(username, app_password),
            timeout=15,
            headers={
                "User-Agent": "AI-Agent-Builder/1.0"
            }
        )

        if response.status_code == 200:

            data = response.json()

            return f"""
WORDPRESS AUTHENTICATION
==============================

Website:
{base_url}

Authentication:
SUCCESS

WordPress User:
{data.get("name", username)}

User ID:
{data.get("id", "Unknown")}

REST API:
Authenticated

Status:
READY FOR APPROVED ACTIONS

No website changes were made.
"""

        elif response.status_code == 401:

            return """
WORDPRESS AUTHENTICATION
==============================

Authentication:
FAILED

Reason:
Invalid username or Application Password.

No website changes were made.
"""

        elif response.status_code == 403:

            return """
WORDPRESS AUTHENTICATION
==============================

Authentication:
FORBIDDEN

Reason:
The authenticated user does not have permission
to access this WordPress REST API endpoint.

No website changes were made.
"""

        else:

            return f"""
WORDPRESS AUTHENTICATION
==============================

Authentication:
FAILED

HTTP Status:
{response.status_code}

No website changes were made.
"""

    except requests.exceptions.Timeout:

        return """
WORDPRESS AUTHENTICATION

Status:
FAILED

Error:
Website request timed out.

No website changes were made.
"""

    except requests.exceptions.RequestException as error:

        return f"""
WORDPRESS AUTHENTICATION

Status:
FAILED

Error:
{error}

No website changes were made.
"""

    except Exception as error:

        return f"""
WORDPRESS AUTHENTICATION

Status:
FAILED

Unexpected Error:
{error}

No website changes were made.
"""

# ==========================================
# WORDPRESS UPDATE PAGE
# STEP 45
# ==========================================

def wordpress_update_page(
    url: str,
    username: str,
    app_password: str,
    page_id: int,
    title: str = None,
    content: str = None
) -> str:
    """
    Update an existing WordPress page using REST API.

    Requires WordPress Application Password.

    IMPORTANT:
    This function only updates fields explicitly provided.
    """

    try:

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        base_url = url.rstrip("/")

        app_password = app_password.replace(" ", "")

        api_url = (
            f"{base_url}/wp-json/wp/v2/pages/{page_id}"
        )

        update_data = {}

        if title is not None:
            update_data["title"] = title

        if content is not None:
            update_data["content"] = content

        if not update_data:

            return """
WORDPRESS PAGE UPDATE

Status:
FAILED

Reason:
No changes were provided.

No website changes were made.
"""

        response = requests.post(
            api_url,
            auth=(username, app_password),
            json=update_data,
            timeout=30,
            headers={
                "User-Agent": "AI-Agent-Builder/1.0"
            }
        )

        if response.status_code in [200, 201]:

            data = response.json()

            return f"""
WORDPRESS PAGE UPDATE
==============================

Status:
SUCCESS

Page ID:
{page_id}

Updated Fields:
{", ".join(update_data.keys())}

Page Title:
{data.get("title", {}).get("rendered", "Unknown")}

Page Link:
{data.get("link", "Unknown")}

WordPress Status:
{data.get("status", "Unknown")}

The approved changes were successfully applied.
"""

        elif response.status_code == 401:

            return """
WORDPRESS PAGE UPDATE
==============================

Status:
AUTHENTICATION FAILED

Reason:
Invalid WordPress username or Application Password.

No website changes were made.
"""

        elif response.status_code == 403:

            return """
WORDPRESS PAGE UPDATE
==============================

Status:
PERMISSION DENIED

Reason:
The WordPress user does not have permission
to modify this page.

No website changes were made.
"""

        elif response.status_code == 404:

            return f"""
WORDPRESS PAGE UPDATE
==============================

Status:
PAGE NOT FOUND

Page ID:
{page_id}

No website changes were made.
"""

        else:

            return f"""
WORDPRESS PAGE UPDATE
==============================

Status:
FAILED

HTTP Status:
{response.status_code}

Response:
{response.text[:500]}

No confirmed website change was reported.
"""

    except requests.exceptions.Timeout:

        return """
WORDPRESS PAGE UPDATE

Status:
FAILED

Error:
WordPress request timed out.

Please verify the website before retrying.
"""

    except requests.exceptions.RequestException as error:

        return f"""
WORDPRESS PAGE UPDATE

Status:
FAILED

Error:
{error}

No confirmed website change was reported.
"""

    except Exception as error:

        return f"""
WORDPRESS PAGE UPDATE

Status:
FAILED

Unexpected Error:
{error}

No confirmed website change was reported.
"""