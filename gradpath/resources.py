"""Where to start learning each skill, and a small goal that shows progress.

Each link was opened and checked on 13 December 2026. A skill with no link has
a goal only, because we did not find a free starting page we could check.
"""

MDN = "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/"
ADOBE = "https://www.adobe.com/learn/"
AUTODESK = "https://www.autodesk.com/learn"
MICROSOFT = "https://learn.microsoft.com/en-us/"
SUPPORT = "https://support.microsoft.com/en-us/"

# Skill -> (where to start, small goal)
RESOURCES = {
    "After Effects": (ADOBE + "after-effects", "Animate a 10-second logo"),
    "ATS": (None, "Explain how a recruiter tracks one applicant from start to finish"),
    "AutoCAD": (AUTODESK, "Draw the floor plan of one room with dimensions"),
    "AWS": ("https://aws.amazon.com/training/learn-about/cloud-practitioner/",
            "Explain what three core AWS services do"),
    "Azure": (MICROSOFT + "training/paths/microsoft-azure-fundamentals-describe-cloud-concepts/",
              "Explain when a company would use cloud services"),
    "C#": (MICROSOFT + "dotnet/csharp/tour-of-csharp/", "Write a console quiz"),
    "C++": ("https://www.learncpp.com/", "Write a number-guessing game"),
    "Canva": ("https://www.canva.com/design-school/", "Design a poster for a student event"),
    "Civil 3D": (AUTODESK, "Create a simple ground surface from points"),
    "Creo": ("https://www.ptc.com/en/education/free-software", "Model a simple bracket"),
    "CSS": (MDN + "Styling_basics", "Style a one-page profile"),
    "Docker": ("https://docs.docker.com/learn/", "Run one of your own programs in a container"),
    "Excel": (SUPPORT + "excel/", "Build a monthly budget with formulas and a chart"),
    "Figma": ("https://help.figma.com/hc/en-us/sections/30880632542743-Figma-Design-for-beginners",
              "Design two linked screens of an app"),
    "Firewalls": ("https://www.cloudflare.com/learning/security/what-is-a-firewall/",
                  "Write three firewall rules for a small office and explain them"),
    "Git": ("https://git-scm.com/book/en/v2", "Create a branch, change a file and merge it"),
    "GitHub": ("https://docs.github.com/en/get-started/using-github/hello-world",
               "Open and merge a pull request in your own project"),
    "HRIS": (None, "List the employee records an HR system needs and why"),
    "HTML": (MDN + "Structuring_content", "Write a one-page profile"),
    "Illustrator": (ADOBE + "illustrator", "Draw a simple logo"),
    "InDesign": (ADOBE + "indesign", "Lay out a two-page leaflet"),
    "Java": ("https://dev.java/learn/getting-started/", "Write a small bank account program"),
    "JavaScript": (MDN + "Scripting", "Build a to-do list that runs in the browser"),
    "Jira": ("https://www.atlassian.com/software/jira/guides/getting-started/introduction",
             "Plan one of your assignments on a board"),
    "Kubernetes": ("https://kubernetes.io/docs/tutorials/kubernetes-basics/",
                   "Run a sample app on a practice cluster"),
    "Linux": ("https://ubuntu.com/tutorials/command-line-for-beginners",
              "Organise a folder using only the command line"),
    "MicroStation": (None, "Draw a simple site plan with dimensions"),
    "MITRE ATT&CK": ("https://attack.mitre.org/resources/",
                     "Match the steps of one known attack to its techniques"),
    "MongoDB": ("https://learn.mongodb.com/", "Store and search a small list of books"),
    "Node.js": ("https://nodejs.org/learn/getting-started/introduction-to-nodejs",
                "Build a small web server with two pages"),
    "Outlook": (SUPPORT + "outlook/outlook-training", "Set up folders, rules and a shared meeting"),
    "pandas": ("https://pandas.pydata.org/docs/getting_started/intro_tutorials/index.html",
               "Clean and summarise a CSV file"),
    "Photoshop": (ADOBE + "photoshop", "Edit a photo using layers and masks"),
    "Power BI": (MICROSOFT + "training/powerplatform/power-bi", "Build a one-page report"),
    "PowerPoint": (SUPPORT + "powerpoint/powerpoint-for-windows-training",
                   "Make a five-slide summary of one subject"),
    "PowerShell": (MICROSOFT + "powershell/scripting/learn/ps101/00-introduction",
                   "Write a script that renames a folder of files"),
    "Premiere Pro": (ADOBE + "premiere-pro", "Edit a one-minute video"),
    "Python": ("https://docs.python.org/3/tutorial/", "Write a script that reads and sums a file"),
    "QuickBooks": ("https://quickbooks.intuit.com/learn-support/en-us/quickbooks-online/"
                   "help-tutorial/get-started/", "Record a month of sales and costs for a small shop"),
    "R": ("https://r4ds.hadley.nz/", "Make two charts from a public dataset"),
    "React": ("https://react.dev/learn", "Build a to-do list with two components"),
    "Revit": (AUTODESK, "Model a one-room building with a door and windows"),
    "Salesforce": ("https://trailhead.salesforce.com/content/learn/trails/force_com_admin_beginner",
                   "Set up contacts and one report in a practice account"),
    "SAP": ("https://learning.sap.com/", "Describe how a purchase moves from order to payment"),
    "SAS": ("https://www.sas.com/en_us/training/offers/free-training.html",
            "Load a dataset and make a summary table"),
    "SolidWorks": ("https://www.solidworks.com/support/training", "Model a simple bracket"),
    "Splunk": ("https://www.splunk.com/en_us/training/free-courses/overview.html",
               "Search a sample log for failed logins"),
    "SQL": ("https://sqlbolt.com/", "Answer five questions about a sample database"),
    "Tableau": ("https://www.tableau.com/learn/training", "Build a dashboard with two charts"),
    "TypeScript": ("https://www.typescriptlang.org/docs/handbook/intro.html",
                   "Add types to a small JavaScript program"),
}


def where_to_start(skill: str) -> str | None:
    return RESOURCES.get(skill, (None, None))[0]


def small_goal(skill: str) -> str:
    return RESOURCES.get(skill, (None, "Build something small"))[1]
