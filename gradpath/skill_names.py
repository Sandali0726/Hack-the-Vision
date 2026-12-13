"""Plain names, resume spellings and links for the O*NET skills we use.

Add a spelling here when the matcher misses a real way of writing a skill.
"""

# O*NET name -> (name we show, other ways people write it)
SKILLS = {
    "Adobe After Effects": ("After Effects", ["aftereffects"]),
    "Adobe Illustrator": ("Illustrator", ["adobe illustrator"]),
    "Adobe InDesign": ("InDesign", []),
    "Adobe Photoshop": ("Photoshop", []),
    "Adobe Premiere Pro": ("Premiere Pro", ["premiere"]),
    "Amazon Redshift": ("Redshift", []),
    "Amazon Web Services AWS software": ("AWS", ["amazon web services"]),
    "Apache Airflow": ("Airflow", []),
    "Apache Hadoop": ("Hadoop", []),
    "Apache Kafka": ("Kafka", []),
    "Apache Spark": ("Spark", ["apache spark"]),
    "Applicant tracking software": (
        "ATS", ["applicant tracking", "greenhouse ats", "taleo"]),
    "Atlassian JIRA": ("Jira", []),
    "Autodesk AutoCAD": ("AutoCAD", ["auto cad"]),
    "Autodesk AutoCAD Civil 3D": ("Civil 3D", ["civil3d"]),
    "Autodesk Revit": ("Revit", []),
    "Bentley MicroStation": ("MicroStation", []),
    "C": ("C", []),
    "C#": ("C#", ["c sharp", "csharp"]),
    "C++": ("C++", ["cpp"]),
    "Canva": ("Canva", []),
    "Cascading style sheets CSS": ("CSS", ["css3", "cascading style sheets"]),
    "Dassault Systemes SolidWorks": ("SolidWorks", ["solid works"]),
    "Docker": ("Docker", []),
    "eMASS": ("eMASS", []),
    "Figma": ("Figma", []),
    "Firewall software": ("Firewalls", ["firewall", "pfsense"]),
    "Git": ("Git", []),
    "GitHub": ("GitHub", []),
    "Go": ("Go", ["golang"]),
    "Google Angular": ("Angular", ["angularjs", "angular.js"]),
    "GraphQL": ("GraphQL", []),
    "Hypertext markup language HTML": ("HTML", ["html5", "hypertext markup language"]),
    "IBM Terraform": ("Terraform", []),
    "Informatica software": ("Informatica", []),
    "Intuit QuickBooks": ("QuickBooks", ["quick books"]),
    "JavaScript": ("JavaScript", ["js", "java script", "ecmascript"]),
    "JavaScript Object Notation JSON": ("JSON", []),
    "Jenkins CI": ("Jenkins", []),
    "jQuery": ("jQuery", []),
    "Kubernetes": ("Kubernetes", ["k8s"]),
    "Linux": ("Linux", ["ubuntu", "debian", "centos", "red hat", "rhel", "fedora"]),
    "Microsoft Access": ("Access", ["microsoft access", "ms access"]),
    "Microsoft Azure Data Factory": ("Azure Data Factory", []),
    "Microsoft Azure software": ("Azure", []),
    "Microsoft Excel": ("Excel", ["microsoft excel", "ms excel", "ms-excel"]),
    "Microsoft Outlook": ("Outlook", ["microsoft outlook", "ms outlook"]),
    "Microsoft Power BI": ("Power BI", ["powerbi"]),
    "Microsoft PowerPoint": ("PowerPoint", ["power point"]),
    "Microsoft PowerShell": ("PowerShell", []),
    "Microsoft SQL Server": ("SQL Server", ["mssql", "ms sql"]),
    "Microsoft SQL Server Integration Services SSIS": ("SSIS", ["integration services"]),
    "MITRE ATT&CK software": ("MITRE ATT&CK", ["mitre attack", "att&ck"]),
    "MongoDB": ("MongoDB", ["mongo"]),
    "MySQL": ("MySQL", []),
    "Node.js": ("Node.js", ["nodejs", "node js", "node"]),
    "NoSQL": ("NoSQL", ["no-sql"]),
    "NumPy": ("NumPy", []),
    "Oracle Database": ("Oracle Database", ["oracle db", "oracle dba", "oracle sql"]),
    "Oracle HRIS": (
        "HRIS", ["hr information system", "human resource information system", "bamboohr"]),
    "Oracle Java": ("Java", []),
    "Oracle PL/SQL": ("PL/SQL", ["plsql", "pl sql"]),
    "pandas": ("pandas", []),
    "PHP": ("PHP", []),
    "PostgreSQL": ("PostgreSQL", ["postgres"]),
    "PTC Creo Parametric": ("Creo", []),
    "PySpark": ("PySpark", []),
    "Python": ("Python", ["python3"]),
    "PyTorch": ("PyTorch", []),
    "R": ("R", ["rstudio", "r studio"]),
    "React": ("React", ["reactjs", "react.js", "react native"]),
    "RESTful API": ("REST APIs", ["rest api", "restful", "rest-api"]),
    "Salesforce software": ("Salesforce", []),
    "SAP software": ("SAP", []),
    "SAS": ("SAS", []),
    "Scala": ("Scala", []),
    "Scikit-learn": ("scikit-learn", ["sklearn", "scikit learn"]),
    "Shell script": (
        "Shell scripting", ["shell script", "shell scripts", "bash"]),
    "Snowflake": ("Snowflake", []),
    "Splunk Enterprise": ("Splunk", []),
    "Spring Boot": ("Spring Boot", ["springboot"]),
    "Spring Framework": ("Spring", ["spring framework", "spring mvc"]),
    "Structured query language SQL": ("SQL", ["structured query language"]),
    "Tableau": ("Tableau", []),
    "Tenable Nessus": ("Nessus", []),
    "TensorFlow": ("TensorFlow", ["tensor flow"]),
    "The MathWorks MATLAB": ("MATLAB", []),
    "Transact-SQL": ("T-SQL", ["transact-sql", "tsql"]),
    "TypeScript": ("TypeScript", []),
    "UNIX": ("UNIX", []),
    "Vue.js": ("Vue.js", ["vue", "vuejs"]),
    "WordPress": ("WordPress", ["word press"]),
    "Workday software": ("Workday", []),
}

# Too vague to tell a student to learn, or covered by the entries above.
UMBRELLAS = {
    "Adobe Creative Cloud software",
    "JavaScript framework software",
    "Microsoft Office software",
    "Relational database management system software",
    "Web application software",
}

# Names that are also ordinary words. They need a capital letter, or a place in
# a list such as "python, excel, react".
COMMON_WORDS = {"Access", "Excel", "Outlook", "React", "Spark", "Spring", "Workday"}

# Easiest to confuse. They must look like a list entry, or be followed by a
# word such as "programming".
STRICT_WORDS = {"C", "Go", "Illustrator", "R"}

# Having the first skill is taken as evidence of the others.
IMPLIES = {
    "Angular": ["JavaScript"],
    "Azure Data Factory": ["Azure"],
    "Civil 3D": ["AutoCAD"],
    "GitHub": ["Git"],
    "jQuery": ["JavaScript"],
    "MongoDB": ["NoSQL"],
    "MySQL": ["SQL"],
    "Node.js": ["JavaScript"],
    "NumPy": ["Python"],
    "pandas": ["Python"],
    "PL/SQL": ["SQL", "Oracle Database"],
    "PostgreSQL": ["SQL"],
    "PySpark": ["Spark", "Python"],
    "PyTorch": ["Python"],
    "React": ["JavaScript"],
    "Redshift": ["AWS"],
    "scikit-learn": ["Python"],
    "Spring": ["Java"],
    "Spring Boot": ["Spring", "Java"],
    "SQL Server": ["SQL"],
    "SSIS": ["SQL Server"],
    "T-SQL": ["SQL Server", "SQL"],
    "TensorFlow": ["Python"],
    "TypeScript": ["JavaScript"],
    "Vue.js": ["JavaScript"],
}

# Suites people list instead of the individual programs.
SUITES = {
    "microsoft office": ["Excel", "PowerPoint", "Outlook"],
    "ms office": ["Excel", "PowerPoint", "Outlook"],
    "office 365": ["Excel", "PowerPoint", "Outlook"],
    "adobe creative suite": ["Photoshop", "Illustrator", "InDesign"],
    "adobe creative cloud": ["Photoshop", "Illustrator", "InDesign"],
}
