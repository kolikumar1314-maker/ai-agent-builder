import json
import os

from ai_router import ask_ai
from tools import (
    calculator,
    get_current_time,
    seo_audit,
    wordpress_connection_test,
    wordpress_get_site_data,
    wordpress_seo_analyzer,
    create_seo_excel_report
)

AGENTS_FILE = "agents.json"


# ==========================================
# AI AGENT CLASS
# ==========================================

class AIAgent:

    def __init__(self, name, role, instructions, tools=None):
        self.name = name
        self.role = role
        self.instructions = instructions
        self.tools = tools or []

    def to_dict(self):
        return {
            "name": self.name,
            "role": self.role,
            "instructions": self.instructions,
            "tools": self.tools
        }


# ==========================================
# LOAD AGENTS
# ==========================================

def load_all_agents():

    if not os.path.exists(AGENTS_FILE):
        return []

    try:

        with open(AGENTS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except Exception:

        return []


# ==========================================
# SAVE AGENTS
# ==========================================

def save_all_agents(agents):

    with open(
        AGENTS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            agents,
            file,
            indent=4,
            ensure_ascii=False
        )


# ==========================================
# CREATE AGENT
# ==========================================

def create_agent():

    print("\n--- Create New Agent ---")

    name = input("Agent ka naam kya hai? ").strip()
    role = input("Agent ka role kya hai? ").strip()
    instructions = input(
        "Agent ko kya kaam karna hai? "
    ).strip()

    print("\nAvailable Tools:")

    print("1. Calculator")
    print("2. Current Time")
    print("3. SEO Audit")
    print("4. WordPress Connection")
    print("5. WordPress Site Data")
    print("6. WordPress SEO Analyzer")
    print("7. Create SEO Excel Report")
    print("8. No Tool")

    tool_choice = input(
        "\nTools select karo "
        "(example: 4,5,6,7): "
    ).strip()

    if not tool_choice:

        print("\nNo Tool selected.")
        tools = []

    else:

        selected_tools = [
            choice.strip()
            for choice in tool_choice.split(",")
        ]

        # ==========================================
        # VALIDATION
        # ==========================================

        valid_choices = {
            "1",
            "2",
            "3",
            "4",
            "5",
            "6",
            "7",
            "8"
        }

        for choice in selected_tools:

            if choice not in valid_choices:

                print("\nInvalid tool choice.")
                return

        # ==========================================
        # NO TOOL
        # ==========================================

        if "8" in selected_tools:

            if len(selected_tools) > 1:

                print(
                    "\nNo Tool ko kisi aur tool ke "
                    "saath select nahi kar sakte."
                )

                return

            tools = []

        else:

            tools = []

            # ==========================================
            # CALCULATOR
            # ==========================================

            if "1" in selected_tools:

                tools.append("calculator")

            # ==========================================
            # CURRENT TIME
            # ==========================================

            if "2" in selected_tools:

                tools.append("get_current_time")

            # ==========================================
            # SEO AUDIT
            # ==========================================

            if "3" in selected_tools:

                tools.append("seo_audit")

            # ==========================================
            # WORDPRESS CONNECTION
            # ==========================================

            if "4" in selected_tools:

                tools.append(
                    "wordpress_connection_test"
                )

            # ==========================================
            # WORDPRESS SITE DATA
            # ==========================================

            if "5" in selected_tools:

                tools.append(
                    "wordpress_get_site_data"
                )

            # ==========================================
            # WORDPRESS SEO ANALYZER
            # ==========================================

            if "6" in selected_tools:

                tools.append(
                    "wordpress_seo_analyzer"
                )

            # ==========================================
            # SEO EXCEL REPORT
            # ==========================================

            if "7" in selected_tools:

                tools.append(
                    "create_seo_excel_report"
                )

    # ==========================================
    # CREATE AGENT
    # ==========================================

    new_agent = AIAgent(
        name,
        role,
        instructions,
        tools
    )

    agents = load_all_agents()

    agents.append(
        new_agent.to_dict()
    )

    save_all_agents(agents)

    print("\nAgent successfully created!")

    print("\nAssigned Tools:")

    if tools:

        for tool in tools:

            print("-", tool)

    else:

        print("- No Tool")


# ==========================================
# SHOW ALL AGENTS
# ==========================================

def show_all_agents():

    agents = load_all_agents()

    if not agents:

        print("\nAbhi koi agent nahi hai.")
        return

    print("\n--- Your Agents ---")

    for index, agent in enumerate(
        agents,
        start=1
    ):

        print(f"\nAgent {index}")

        print(
            "Name:",
            agent.get("name", "")
        )

        print(
            "Role:",
            agent.get("role", "")
        )

        print(
            "Instructions:",
            agent.get("instructions", "")
        )

        print(
            "Tools:",
            ", ".join(
                agent.get("tools", [])
            ) or "No Tool"
        )


# ==========================================
# SELECT AGENT
# ==========================================

def select_agent():

    agents = load_all_agents()

    if not agents:

        print("\nAbhi koi agent nahi hai.")
        return

    print("\n--- Select Agent ---")

    for index, agent in enumerate(
        agents,
        start=1
    ):

        print(
            f"{index}. "
            f"{agent.get('name', 'Unnamed Agent')}"
        )

    try:

        choice = int(
            input(
                "\nKaunsa agent select karna hai? "
            )
        )

        if choice < 1 or choice > len(agents):

            print("\nInvalid agent number.")
            return

        selected_agent = agents[
            choice - 1
        ]

        print(
            "\n=============================="
        )

        print(
            "       SELECTED AGENT"
        )

        print(
            "=============================="
        )

        print(
            "Name:",
            selected_agent.get(
                "name",
                ""
            )
        )

        print(
            "Role:",
            selected_agent.get(
                "role",
                ""
            )
        )

        print(
            "Instructions:",
            selected_agent.get(
                "instructions",
                ""
            )
        )

        print(
            "Tools:",
            ", ".join(
                selected_agent.get(
                    "tools",
                    []
                )
            ) or "No Tool"
        )

        print(
            "\nAgent successfully selected!"
        )

        chat_with_agent(
            selected_agent
        )

    except ValueError:

        print(
            "\nPlease enter a valid number."
        )


# ==========================================
# CHAT WITH AGENT
# ==========================================

def chat_with_agent(agent):

    print(
        "\n=============================="
    )

    print(
        f"      CHAT WITH "
        f"{agent.get('name', 'Agent')}"
    )

    print(
        "=============================="
    )

    print(
        "\nAgent Name:",
        agent.get("name", "")
    )

    print(
        "Agent Role:",
        agent.get("role", "")
    )

    print(
        "Agent Instructions:",
        agent.get("instructions", "")
    )

    print(
        "Agent Tools:",
        ", ".join(
            agent.get("tools", [])
        ) or "No Tool"
    )

    print(
        "\nChat start ho gayi!"
    )

    print(
        "Chat band karne ke liye "
        "'exit' type karo.\n"
    )

    # ==========================================
    # SYSTEM PROMPT
    # ==========================================

    system_prompt = f"""
You are an AI Agent.

Agent Name:
{agent.get("name", "")}

Agent Role:
{agent.get("role", "")}

Agent Instructions:
{agent.get("instructions", "")}

Available Tools:
{", ".join(agent.get("tools", [])) or "No Tool"}

IMPORTANT RULES:

1. Follow the agent instructions.
2. Never invent website data.
3. Only use actual data returned by tools.
4. Never claim that a website was changed unless
   a modification tool actually performed the change.
5. Current WordPress tools are READ-ONLY.
6. Clearly separate actual findings from recommendations.
7. Do not create fake SEO scores.
8. Do not claim that an action was completed when
   it was not actually executed.

For SEO analysis provide:

1. Problem
2. Why it matters
3. Recommended fix
4. Exact suggested change
5. Priority
6. Proposed WordPress action

Focus on:

- SEO title
- Meta description
- H1
- H2/H3
- Canonical
- Images and ALT text
- Content
- Internal links
- Robots
- Viewport
- Technical SEO
- WordPress SEO
"""


    while True:

        user_message = input(
            "You: "
        ).strip()

        if user_message.lower() == "exit":

            print(
                "\nChat ended."
            )

            break

        if not user_message:

            print(
                "Please kuch type karo."
            )

            continue

        try:

            agent_tools = agent.get(
                "tools",
                []
            )

            # ==========================================
            # WORDPRESS AGENT
            # ==========================================

            wordpress_tools = [
                "wordpress_connection_test",
                "wordpress_get_site_data",
                "wordpress_seo_analyzer"
            ]

            has_wordpress_tools = any(
                tool in agent_tools
                for tool in wordpress_tools
            )

            # ==========================================
            # WEBSITE URL DETECTION
            # ==========================================

            is_website = (
                "." in user_message
                and " " not in user_message
            )

            if (
                has_wordpress_tools
                and is_website
            ):

                website_url = (
                    user_message
                )

                # ==========================================
                # CONNECTION
                # ==========================================

                if (
                    "wordpress_connection_test"
                    in agent_tools
                ):

                    print(
                        "\nTesting WordPress Connection..."
                    )

                    connection_report = (
                        wordpress_connection_test(
                            website_url
                        )
                    )

                    print(
                        "\nWordPress Connection "
                        "Test completed."
                    )

                    print(
                        f"\n{agent['name']}:"
                    )

                    print(
                        connection_report
                    )

                else:

                    connection_report = (
                        "Connection test tool "
                        "was not selected."
                    )

                # ==========================================
                # SITE DATA
                # ==========================================

                if (
                    "wordpress_get_site_data"
                    in agent_tools
                ):

                    print(
                        "\nGetting WordPress Site Data..."
                    )

                    site_data = (
                        wordpress_get_site_data(
                            website_url
                        )
                    )

                    print(
                        "\nWordPress Site Data retrieved."
                    )

                else:

                    site_data = (
                        "WordPress site data "
                        "tool was not selected."
                    )

                # ==========================================
                # SEO ANALYZER
                # ==========================================

                if (
                    "wordpress_seo_analyzer"
                    in agent_tools
                ):

                    print(
                        "\nRunning WordPress SEO Analyzer..."
                    )

                    seo_report = (
                        wordpress_seo_analyzer(
                            website_url
                        )
                    )

                    print(
                        "\nWordPress SEO Analysis completed."
                    )

                else:

                    seo_report = (
                        "WordPress SEO analyzer "
                        "was not selected."
                    )

                # ==========================================
                # SEND DATA TO AI
                # ==========================================

                print(
                    "\nSending WordPress data "
                    "to AI Router..."
                )

                final_prompt = f"""
{system_prompt}

USER WEBSITE:
{website_url}

==========================================
WORDPRESS CONNECTION
==========================================

{connection_report}

==========================================
WORDPRESS SITE DATA
==========================================

{site_data}

==========================================
WORDPRESS SEO ANALYSIS
==========================================

{seo_report}

==========================================
TASK
==========================================

Analyze the actual website data.

Use ONLY the information provided above.

Create a practical SEO improvement plan.

For every actual issue provide:

1. Problem
2. Why It Matters
3. Recommended Fix
4. Exact Suggested Change
5. Priority
6. Proposed WordPress Action

At the end provide:

CURRENT WEBSITE STATUS

CURRENT SEO SCORE
Only if an actual score was provided.

TOTAL ISSUES FOUND

HIGH PRIORITY ISSUES

MEDIUM PRIORITY ISSUES

LOW PRIORITY ISSUES

IMPORTANT:
Do not invent information.
Do not invent scores.
Do not claim website changes.
This analysis is READ-ONLY.
"""

                response = ask_ai(
                    final_prompt
                )

                print(
                    f"\n{agent['name']}:"
                )

                print(response)

                # ==========================================
                # EXCEL REPORT
                # ==========================================

                if (
                    "create_seo_excel_report"
                    in agent_tools
                ):

                    print(
                        "\nPreparing SEO Excel report..."
                    )

                    excel_prompt = f"""
You are preparing data for an SEO Excel report.

Website:
{website_url}

SEO Analysis:
{response}

Return ONLY a Python-style list of dictionaries.

Every dictionary must contain exactly:

issue
problem
why_it_matters
recommended_fix
exact_change
priority
wordpress_action

Return only the list.
Do not add markdown.
Do not add explanations.
"""

                    try:

                        structured_response = (
                            ask_ai(
                                excel_prompt
                            )
                        )

                        import ast

                        cleaned_response = (
                            structured_response
                            .replace(
                                "```python",
                                ""
                            )
                            .replace(
                                "```",
                                ""
                            )
                            .strip()
                        )

                        report_data = (
                            ast.literal_eval(
                                cleaned_response
                            )
                        )

                        if not isinstance(
                            report_data,
                            list
                        ):

                            raise ValueError(
                                "AI did not return a list."
                            )

                        file_name = (
                            "wordpress_seo_report.xlsx"
                        )

                        excel_result = (
                            create_seo_excel_report(
                                report_data,
                                file_name
                            )
                        )

                        if (
                            isinstance(
                                excel_result,
                                str
                            )
                            and
                            excel_result.endswith(
                                ".xlsx"
                            )
                        ):

                            print(
                                "\nSEO Excel Report "
                                "created successfully."
                            )

                            print(
                                "Excel File:",
                                excel_result
                            )

                        else:

                            print(
                                "\nExcel Report Error:"
                            )

                            print(
                                excel_result
                            )

                    except Exception as excel_error:

                        print(
                            "\nExcel report "
                            "could not be created."
                        )

                        print(
                            "Reason:",
                            excel_error
                        )

                # ==========================================
                # APPROVAL
                # ==========================================

                print(
                    "\n=============================="
                )

                print(
                    "       APPROVAL REQUIRED"
                )

                print(
                    "=============================="
                )

                print(
                    "\nSEO analysis and recommended "
                    "fixes are ready."
                )

                print(
                    "\nNo website changes have been made."
                )

                approval = input(
                    "\nKya aap recommended changes ko "
                    "website par apply karne ke liye "
                    "agree karte hain? (YES/NO): "
                ).strip().lower()

                if approval in [
                    "yes",
                    "y"
                ]:

                    print(
                        "\nApproval received."
                    )

                    print(
                        "\nIMPORTANT:"
                    )

                    print(
                        "Abhi WordPress modification "
                        "tools available nahi hain."
                    )

                    print(
                        "Isliye website par koi "
                        "change execute nahi hua."
                    )

                    print(
                        "\nNext phase me secure "
                        "WordPress modification tools "
                        "add kiye jayenge."
                    )

                else:

                    print(
                        "\nNo changes were made "
                        "to the website."
                    )

                continue

            # ==========================================
            # NORMAL SEO AUDIT
            # ==========================================

            if (
                "seo_audit"
                in agent_tools
                and is_website
            ):

                print(
                    "\nRunning SEO Audit..."
                )

                audit_report = (
                    seo_audit(
                        user_message
                    )
                )

                print(
                    "\nSEO Audit completed."
                )

                final_prompt = f"""
{system_prompt}

Website:
{user_message}

SEO Audit Report:

{audit_report}

Analyze only the provided audit.

For every issue include:

1. Problem
2. Why it matters
3. Recommended fix
4. Exact suggested change
5. Priority

Do not invent information.
"""

                print(
                    "\nSending audit to AI Router..."
                )

                response = ask_ai(
                    final_prompt
                )

                print(
                    f"\n{agent['name']}:"
                )

                print(response)

                continue

            # ==========================================
            # NORMAL AI QUESTION
            # ==========================================

            response = ask_ai(
                f"""
{system_prompt}

User Question:
{user_message}
"""
            )

            print(
                f"\n{agent['name']}:"
            )

            print(response)

        except Exception as error:

            print(
                "\nAgent Error:"
            )

            print(error)


# ==========================================
# EDIT AGENT
# ==========================================

def edit_agent():

    agents = load_all_agents()

    if not agents:

        print(
            "\nAbhi koi agent nahi hai."
        )

        return

    print(
        "\n--- Select Agent to Edit ---"
    )

    for index, agent in enumerate(
        agents,
        start=1
    ):

        print(
            f"{index}. {agent['name']}"
        )

    try:

        choice = int(
            input(
                "\nKaunsa agent edit karna hai? "
            )
        )

        if (
            choice < 1
            or choice > len(agents)
        ):

            print(
                "\nInvalid agent number."
            )

            return

        selected_agent = agents[
            choice - 1
        ]

        print(
            "\nCurrent Agent Details:"
        )

        print(
            "Name:",
            selected_agent["name"]
        )

        print(
            "Role:",
            selected_agent["role"]
        )

        print(
            "Instructions:",
            selected_agent["instructions"]
        )

        print(
            "Tools:",
            ", ".join(
                selected_agent.get(
                    "tools",
                    []
                )
            ) or "No Tool"
        )

        print(
            "\nNew details enter karo."
        )

        new_name = input(
            "New Agent Name: "
        ).strip()

        new_role = input(
            "New Agent Role: "
        ).strip()

        new_instructions = input(
            "New Instructions: "
        ).strip()

        # Blank input means keep old value

        if new_name:
            selected_agent["name"] = new_name

        if new_role:
            selected_agent["role"] = new_role

        if new_instructions:
            selected_agent[
                "instructions"
            ] = new_instructions

        save_all_agents(
            agents
        )

        print(
            "\nAgent successfully updated!"
        )

    except ValueError:

        print(
            "\nPlease enter a valid number."
        )


# ==========================================
# DELETE AGENT
# ==========================================

def delete_agent():

    agents = load_all_agents()

    if not agents:

        print(
            "\nAbhi koi agent nahi hai."
        )

        return

    print(
        "\n--- Select Agent to Delete ---"
    )

    for index, agent in enumerate(
        agents,
        start=1
    ):

        print(
            f"{index}. {agent['name']}"
        )

    try:

        choice = int(
            input(
                "\nKaunsa agent delete karna hai? "
            )
        )

        if (
            choice < 1
            or choice > len(agents)
        ):

            print(
                "\nInvalid agent number."
            )

            return

        deleted_agent = agents.pop(
            choice - 1
        )

        save_all_agents(
            agents
        )

        print(
            f"\nAgent "
            f"'{deleted_agent['name']}' "
            f"successfully deleted!"
        )

    except ValueError:

        print(
            "\nPlease enter a valid number."
        )


# ==========================================
# MAIN MENU
# ==========================================

while True:

    print(
        "\n=============================="
    )

    print(
        "       AI AGENT BUILDER"
    )

    print(
        "=============================="
    )

    print(
        "\n1. Create New Agent"
    )

    print(
        "2. Show All Agents"
    )

    print(
        "3. Select Agent"
    )

    print(
        "4. Edit Agent"
    )

    print(
        "5. Delete Agent"
    )

    print(
        "6. Exit"
    )

    choice = input(
        "\nChoose an option: "
    ).strip()

    if choice == "1":

        create_agent()

    elif choice == "2":

        show_all_agents()

    elif choice == "3":

        select_agent()

    elif choice == "4":

        edit_agent()

    elif choice == "5":

        delete_agent()

    elif choice == "6":

        print(
            "\nAI Agent Builder closed."
        )

        break

    else:

        print(
            "\nInvalid option. Please try again."
        )