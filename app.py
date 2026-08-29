# from flask import Flask, render_template, request, jsonify
# import pandas as pd
# import re

# app = Flask(__name__)

# # ---------------------------------------------------------
# # Load TNEA dataset
# # ---------------------------------------------------------
# df = pd.read_csv("TNEA_Cutoff_2025_Clean.csv")

# df.columns = [str(c).strip() for c in df.columns]

# COMMUNITY_COLS = ["OC", "BC", "BCM", "MBC", "SC", "SCA", "ST"]


# # ---------------------------------------------------------
# # Home page
# # ---------------------------------------------------------
# @app.route("/")
# def home():
#     colleges = df["College Name"].nunique() if "College Name" in df.columns else 0

#     return render_template(
#         "index.html",
#         records=len(df),
#         colleges=colleges
#     )


# # ---------------------------------------------------------
# # Extract cutoff
# # ---------------------------------------------------------
# def extract_cutoff(text):

#     patterns = [
#         r"cutoff\s*(?:is|=|:)?\s*(\d+(?:\.\d+)?)",
#         r"cut\s*off\s*(?:is|=|:)?\s*(\d+(?:\.\d+)?)",
#         r"\b(\d{2,3}(?:\.\d+)?)\b"
#     ]

#     for pattern in patterns:

#         match = re.search(pattern, text.lower())

#         if match:
#             value = float(match.group(1))

#             if 0 <= value <= 200:
#                 return value

#     return None


# # ---------------------------------------------------------
# # Extract community
# # ---------------------------------------------------------
# # def extract_community(text):

# #     text_upper = text.upper()

# #     for community in COMMUNITY_COLS:

# #         if re.search(
# #             r"\b" + re.escape(community) + r"\b",
# #             text_upper
# #         ):
# #             return community

# #     return None

# def extract_community(text):
#     """
#     Detect community ONLY if the student explicitly mentions it.
#     Never return OC as a default.
#     """

#     text_upper = text.upper().strip()

#     for community in COMMUNITY_COLS:

#         # Exact community match only
#         if re.search(r"(?<![A-Z])" + re.escape(community) + r"(?![A-Z])", text_upper):
#             return community

#     return None


# # ---------------------------------------------------------
# # Extract branch
# # ---------------------------------------------------------
# def extract_branch(text):

#     text_lower = text.lower()

#     branch_map = {
#         "cse": ["cse", "computer science", "computer science engineering"],
#         "ece": ["ece", "electronics", "electronics and communication"],
#         "eee": ["eee", "electrical", "electrical and electronics"],
#         "mech": ["mech", "mechanical"],
#         "civil": ["civil"],
#         "it": ["it", "information technology"],
#         "aids": ["aids", "artificial intelligence and data science"],
#         "aiml": ["aiml", "artificial intelligence and machine learning"]
#     }

#     for branch_code, keywords in branch_map.items():

#         for keyword in keywords:

#             if keyword in text_lower:
#                 return branch_code

#     return None


# # ---------------------------------------------------------
# # Extract district
# # ---------------------------------------------------------
# def extract_district(text):

#     if "District" not in df.columns:
#         return None

#     text_lower = text.lower()

#     districts = (
#         df["District"]
#         .dropna()
#         .astype(str)
#         .unique()
#     )

#     for district in districts:

#         if district.lower() in text_lower:
#             return district

#     return None


# # ---------------------------------------------------------
# # Branch matching
# # ---------------------------------------------------------
# def branch_matches(row_branch, requested_branch):

#     if not requested_branch:
#         return True

#     value = str(row_branch).lower()

#     branch_keywords = {

#         "cse": [
#             "computer science",
#             "cse"
#         ],

#         "ece": [
#             "electronics",
#             "communication",
#             "ece"
#         ],

#         "eee": [
#             "electrical",
#             "eee"
#         ],

#         "mech": [
#             "mechanical",
#             "mech"
#         ],

#         "civil": [
#             "civil"
#         ],

#         "it": [
#             "information technology",
#             " it",
#             "it "
#         ],

#         "aids": [
#             "artificial intelligence and data science",
#             "ai & ds",
#             "aids"
#         ],

#         "aiml": [
#             "artificial intelligence and machine learning",
#             "ai & ml",
#             "aiml"
#         ]
#     }

#     keywords = branch_keywords.get(
#         requested_branch,
#         [requested_branch]
#     )

#     return any(keyword in value for keyword in keywords)


# # ---------------------------------------------------------
# # Recommendation
# # ---------------------------------------------------------
# def recommend_colleges(
#     cutoff,
#     community,
#     branch=None,
#     district=None
# ):

#     result = df.copy()

#     if community not in result.columns:

#         return []

#     result[community] = pd.to_numeric(
#         result[community],
#         errors="coerce"
#     )

#     result = result.dropna(
#         subset=[community]
#     )

#     # Student cutoff >= college cutoff
#     result = result[
#         result[community] <= cutoff
#     ]

#     # District filter
#     if district and "District" in result.columns:

#         result = result[
#             result["District"]
#             .astype(str)
#             .str.lower()
#             .str.strip()
#             == district.lower().strip()
#         ]

#     # Branch filter
#     if branch and "Branch" in result.columns:

#         result = result[
#             result["Branch"]
#             .apply(
#                 lambda x: branch_matches(x, branch)
#             )
#         ]

#     # Closest cutoff first
#     result = result.sort_values(
#         by=community,
#         ascending=False
#     )

#     result = result.drop_duplicates(
#         subset=["College Name", "Branch"]
#     )

#     return result.head(20)


# # ---------------------------------------------------------
# # Chat API
# # ---------------------------------------------------------
# # @app.route("/chat", methods=["POST"])
# # def chat():

#     data = request.get_json()

#     message = data.get("message", "").strip()

#     if not message:

#         return jsonify({
#             "reply": "Please enter your question."
#         })

#     cutoff = extract_cutoff(message)

#     community = extract_community(message)

#     branch = extract_branch(message)

#     district = extract_district(message)


#     # -----------------------------------------------------
#     # No cutoff
#     # -----------------------------------------------------
#     if cutoff is None:

#         return jsonify({
#             "reply":
#                 "🎓 Please tell me your TNEA cutoff mark first.<br><br>"
#                 "For example:<br>"
#                 "<b>My cutoff is 185</b>"
#         })


#     # -----------------------------------------------------
#     # Cutoff available but community missing
#     # -----------------------------------------------------
#     if community is None:

#         return jsonify({
#             "reply":
#                 f"Your cutoff is <b>{cutoff:g}</b>. 👍<br><br>"
#                 "Before I recommend colleges, please tell me your "
#                 "<b>community/category</b>.<br><br>"
#                 "<b>OC, BC, BCM, MBC, SC, SCA, or ST</b>",
#             "need_community": True
#         })


#     # -----------------------------------------------------
#     # Get recommendations
#     # -----------------------------------------------------
#     results = recommend_colleges(
#         cutoff,
#         community,
#         branch,
#         district
#     )


#     # -----------------------------------------------------
#     # No results
#     # -----------------------------------------------------
#     if len(results) == 0:

#         return jsonify({
#             "reply":
#                 f"No suitable colleges were found for "
#                 f"<b>{cutoff:g}</b> cutoff in <b>{community}</b>."
#         })


#     # -----------------------------------------------------
#     # Create cards
#     # -----------------------------------------------------
#     colleges = []

#     for _, row in results.iterrows():

#         colleges.append({

#             "code": str(
#                 row.get("College Code", "")
#             ),

#             "name": str(
#                 row.get("College Name", "")
#             ),

#             "district": str(
#                 row.get("District", "")
#             ),

#             "branch": str(
#                 row.get("Branch", "")
#             ),

#             "cutoff": str(
#                 row.get(community, "")
#             )
#         })


#     reply = (
#         f"🎯 I found <b>{len(colleges)}</b> possible "
#         f"college options for you.<br><br>"
#         f"<b>Cutoff:</b> {cutoff:g}<br>"
#         f"<b>Community:</b> {community}"
#     )

#     if branch:
#         reply += f"<br><b>Branch:</b> {branch.upper()}"

#     if district:
#         reply += f"<br><b>District:</b> {district}"


#     return jsonify({

#         "reply": reply,

#         "colleges": colleges

#     })

# @app.route("/chat", methods=["POST"])
# def chat():

#     data = request.get_json()
#     message = data.get("message", "").strip()

#     if not message:
#         return jsonify({
#             "reply": "Please enter your question."
#         })

#     # Detect ONLY what the student actually entered
#     cutoff = extract_cutoff(message)
#     community = extract_community(message)
#     branch = extract_branch(message)
#     district = extract_district(message)

#     # -----------------------------------------------------
#     # STEP 1: Cutoff missing
#     # -----------------------------------------------------
#     if cutoff is None:

#         return jsonify({
#             "reply":
#                 "🎓 Please tell me your TNEA cutoff mark first.<br><br>"
#                 "For example:<br>"
#                 "<b>My cutoff is 185</b>"
#         })

#     # -----------------------------------------------------
#     # STEP 2: Cutoff given but community NOT given
#     # -----------------------------------------------------
#     if community is None:

#         return jsonify({
#             "reply":
#                 f"Your cutoff is <b>{cutoff:g}</b>. 👍<br><br>"
#                 "Before I recommend colleges, I need your "
#                 "<b>community/category</b>.<br><br>"
#                 "Please select or enter one of:<br><br>"
#                 "<b>OC</b> &nbsp; "
#                 "<b>BC</b> &nbsp; "
#                 "<b>BCM</b> &nbsp; "
#                 "<b>MBC</b> &nbsp; "
#                 "<b>SC</b> &nbsp; "
#                 "<b>SCA</b> &nbsp; "
#                 "<b>ST</b>"
#         })

#     # -----------------------------------------------------
#     # STEP 3: Cutoff + community available
#     # -----------------------------------------------------
#     results = recommend_colleges(
#         cutoff,
#         community,
#         branch,
#         district
#     )

#     # -----------------------------------------------------
#     # STEP 4: No results
#     # -----------------------------------------------------
#     if len(results) == 0:

#         return jsonify({
#             "reply":
#                 f"No suitable colleges were found for "
#                 f"<b>{cutoff:g}</b> cutoff in "
#                 f"<b>{community}</b>."
#         })

#     # -----------------------------------------------------
#     # STEP 5: Create college cards
#     # -----------------------------------------------------
#     colleges = []

#     for _, row in results.iterrows():

#         colleges.append({
#             "code": str(row.get("College Code", "")),
#             "name": str(row.get("College Name", "")),
#             "district": str(row.get("District", "")),
#             "branch": str(row.get("Branch", "")),
#             "cutoff": str(row.get(community, ""))
#         })

#     reply = (
#         f"🎯 I found <b>{len(colleges)}</b> possible "
#         f"college options for you.<br><br>"
#         f"<b>Cutoff:</b> {cutoff:g}<br>"
#         f"<b>Community:</b> {community}"
#     )

#     if branch:
#         reply += f"<br><b>Branch:</b> {branch.upper()}"

#     if district:
#         reply += f"<br><b>District:</b> {district}"

#     return jsonify({
#         "reply": reply,
#         "colleges": colleges
#     })

# # ---------------------------------------------------------
# # Run
# # ---------------------------------------------------------
# if __name__ == "__main__":

#     app.run(
#         debug=True,
#         port=5000
#     )

from flask import Flask, render_template, request, jsonify, session
import pandas as pd
import re

app = Flask(__name__)

# Secret key for remembering conversation
app.secret_key = "tnea_chatbot_secret_key_2026"

# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------

df = pd.read_csv("TNEA_Cutoff_2025_Clean.csv")

df.columns = [str(c).strip() for c in df.columns]

COMMUNITY_COLS = ["OC", "BC", "BCM", "MBC", "SC", "SCA", "ST"]


# ---------------------------------------------------------
# HOME
# ---------------------------------------------------------

@app.route("/")
def home():

    colleges = 0

    if "College Name" in df.columns:
        colleges = df["College Name"].nunique()

    return render_template(
        "index.html",
        records=len(df),
        colleges=colleges
    )


# ---------------------------------------------------------
# EXTRACT CUTOFF
# ---------------------------------------------------------

def extract_cutoff(text):

    text = text.lower().strip()

    # Example:
    # cutoff 185
    # cutoff is 185
    # cut off 185
    # my cutoff is 185

    patterns = [
        r"cut\s*off\s*(?:is|=|:)?\s*(\d+(?:\.\d+)?)",
        r"cutoff\s*(?:is|=|:)?\s*(\d+(?:\.\d+)?)"
    ]

    for pattern in patterns:

        match = re.search(pattern, text)

        if match:

            value = float(match.group(1))

            if 0 <= value <= 200:
                return value

    # If the complete message is only a number
    if re.fullmatch(r"\d+(?:\.\d+)?", text):

        value = float(text)

        if 0 <= value <= 200:
            return value

    return None


# ---------------------------------------------------------
# EXTRACT COMMUNITY
# IMPORTANT:
# NEVER DEFAULT TO OC
# ---------------------------------------------------------

def extract_community(text):

    text = text.upper().strip()

    # Only accept an explicitly typed community.
    # There is NO default community.

    for community in COMMUNITY_COLS:

        pattern = r"(?<![A-Z0-9])" + re.escape(community) + r"(?![A-Z0-9])"

        if re.search(pattern, text):

            return community

    return None


# ---------------------------------------------------------
# EXTRACT BRANCH
# ---------------------------------------------------------

def extract_branch(text):

    text = text.lower()

    branch_map = {

        "cse": [
            "cse",
            "computer science",
            "computer science engineering"
        ],

        "ece": [
            "ece",
            "electronics",
            "electronics and communication"
        ],

        "eee": [
            "eee",
            "electrical",
            "electrical and electronics"
        ],

        "mech": [
            "mech",
            "mechanical"
        ],

        "civil": [
            "civil"
        ],

        "it": [
            "information technology"
        ],

        "aids": [
            "aids",
            "artificial intelligence and data science"
        ],

        "aiml": [
            "aiml",
            "artificial intelligence and machine learning"
        ]
    }

    for branch, keywords in branch_map.items():

        for keyword in keywords:

            if keyword in text:
                return branch

    return None


# ---------------------------------------------------------
# EXTRACT DISTRICT
# ---------------------------------------------------------

def extract_district(text):

    if "District" not in df.columns:
        return None

    text = text.lower()

    districts = (
        df["District"]
        .dropna()
        .astype(str)
        .unique()
    )

    # Longest names first
    districts = sorted(
        districts,
        key=len,
        reverse=True
    )

    for district in districts:

        if district.lower() in text:

            return district

    return None


# ---------------------------------------------------------
# BRANCH MATCH
# ---------------------------------------------------------

def branch_matches(branch_value, requested_branch):

    if not requested_branch:
        return True

    value = str(branch_value).lower()

    keywords = {

        "cse": [
            "computer science",
            "cse"
        ],

        "ece": [
            "electronics",
            "communication",
            "ece"
        ],

        "eee": [
            "electrical",
            "eee"
        ],

        "mech": [
            "mechanical",
            "mech"
        ],

        "civil": [
            "civil"
        ],

        "it": [
            "information technology"
        ],

        "aids": [
            "artificial intelligence and data science",
            "aids"
        ],

        "aiml": [
            "artificial intelligence and machine learning",
            "aiml"
        ]
    }

    selected = keywords.get(
        requested_branch,
        [requested_branch]
    )

    return any(
        keyword in value
        for keyword in selected
    )


# ---------------------------------------------------------
# RECOMMEND COLLEGES
# ---------------------------------------------------------

def recommend_colleges(
    cutoff,
    community,
    branch=None,
    district=None
):

    result = df.copy()

    # NEVER use OC automatically
    if not community:
        return pd.DataFrame()

    if community not in result.columns:
        return pd.DataFrame()

    # Convert selected community cutoff
    result[community] = pd.to_numeric(
        result[community],
        errors="coerce"
    )

    result = result.dropna(
        subset=[community]
    )

    # Student cutoff >= college cutoff
    result = result[
        result[community] <= cutoff
    ]

    # District
    if district and "District" in result.columns:

        result = result[
            result["District"]
            .astype(str)
            .str.strip()
            .str.lower()
            == district.strip().lower()
        ]

    # Branch
    if branch and "Branch" in result.columns:

        result = result[
            result["Branch"].apply(
                lambda x:
                branch_matches(x, branch)
            )
        ]

    # Highest eligible cutoff first
    result = result.sort_values(
        by=community,
        ascending=False
    )

    if "College Name" in result.columns and "Branch" in result.columns:

        result = result.drop_duplicates(
            subset=["College Name", "Branch"]
        )

    return result.head(20)


# ---------------------------------------------------------
# CHAT
# ---------------------------------------------------------

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()

    message = str(
        data.get("message", "")
    ).strip()

    if not message:

        return jsonify({
            "reply": "Please enter your question."
        })


    # -----------------------------------------------------
    # Extract ONLY information actually written by user
    # -----------------------------------------------------

    new_cutoff = extract_cutoff(message)

    new_community = extract_community(message)

    new_branch = extract_branch(message)

    new_district = extract_district(message)


    # -----------------------------------------------------
    # SAVE CUTOFF ONLY IF USER GAVE ONE
    # -----------------------------------------------------

    if new_cutoff is not None:

        session["cutoff"] = new_cutoff


    # -----------------------------------------------------
    # SAVE COMMUNITY ONLY IF USER EXPLICITLY GAVE ONE
    # -----------------------------------------------------

    if new_community is not None:

        session["community"] = new_community


    # -----------------------------------------------------
    # SAVE BRANCH
    # -----------------------------------------------------

    if new_branch is not None:

        session["branch"] = new_branch


    # -----------------------------------------------------
    # SAVE DISTRICT
    # -----------------------------------------------------

    if new_district is not None:

        session["district"] = new_district


    # -----------------------------------------------------
    # GET CURRENT SESSION VALUES
    # -----------------------------------------------------

    cutoff = session.get("cutoff")

    community = session.get("community")

    branch = session.get("branch")

    district = session.get("district")


    # -----------------------------------------------------
    # CRITICAL:
    # IF USER ONLY ENTERS CUTOFF,
    # COMMUNITY MUST BE NONE
    # -----------------------------------------------------

    if cutoff is not None and new_community is None:

        # If this is the first cutoff message
        # and no community has ever been supplied

        if community is None:

            return jsonify({

                "reply":
                    f"Your cutoff is <b>{cutoff:g}</b>. 👍<br><br>"
                    "Before I recommend colleges, I need your "
                    "<b>community/category</b>.<br><br>"
                    "Please enter one of these:<br><br>"
                    "🟣 <b>OC</b><br>"
                    "🔵 <b>BC</b><br>"
                    "🟢 <b>BCM</b><br>"
                    "🟠 <b>MBC</b><br>"
                    "🔴 <b>SC</b><br>"
                    "🟡 <b>SCA</b><br>"
                    "⚫ <b>ST</b>"
            })


    # -----------------------------------------------------
    # NO CUTOFF
    # -----------------------------------------------------

    if cutoff is None:

        return jsonify({

            "reply":
                "🎓 Please tell me your TNEA cutoff first.<br><br>"
                "Example:<br>"
                "<b>My cutoff is 185</b>"
        })


    # -----------------------------------------------------
    # NO COMMUNITY
    # -----------------------------------------------------

    if community is None:

        return jsonify({

            "reply":
                f"Your cutoff is <b>{cutoff:g}</b>.<br><br>"
                "Please tell me your "
                "<b>community/category</b>:<br><br>"
                "<b>OC, BC, BCM, MBC, SC, SCA, or ST</b>"
        })


    # -----------------------------------------------------
    # GET COLLEGE RESULTS
    # -----------------------------------------------------

    results = recommend_colleges(
        cutoff=cutoff,
        community=community,
        branch=branch,
        district=district
    )


    # -----------------------------------------------------
    # NO RESULTS
    # -----------------------------------------------------

    if results.empty:

        return jsonify({

            "reply":
                f"I couldn't find suitable college options for "
                f"<b>{cutoff:g}</b> cutoff under "
                f"<b>{community}</b>."
        })


    # -----------------------------------------------------
    # COLLEGE CARDS
    # -----------------------------------------------------

    colleges = []

    for _, row in results.iterrows():

        colleges.append({

            "code": str(
                row.get(
                    "College Code",
                    ""
                )
            ),

            "name": str(
                row.get(
                    "College Name",
                    ""
                )
            ),

            "district": str(
                row.get(
                    "District",
                    ""
                )
            ),

            "branch": str(
                row.get(
                    "Branch",
                    ""
                )
            ),

            "cutoff": str(
                row.get(
                    community,
                    ""
                )
            )
        })


    # -----------------------------------------------------
    # RESPONSE
    # -----------------------------------------------------

    reply = (
        f"🎯 I found <b>{len(colleges)}</b> possible "
        f"college options.<br><br>"
        f"<b>Your cutoff:</b> {cutoff:g}<br>"
        f"<b>Your community:</b> {community}"
    )

    if branch:

        reply += (
            f"<br><b>Branch:</b> "
            f"{branch.upper()}"
        )

    if district:

        reply += (
            f"<br><b>District:</b> "
            f"{district}"
        )


    return jsonify({

        "reply": reply,

        "colleges": colleges

    })


# ---------------------------------------------------------
# NEW CHAT
# ---------------------------------------------------------

@app.route("/new-chat", methods=["POST"])
def new_chat():

    session.clear()

    return jsonify({
        "success": True
    })


# ---------------------------------------------------------
# RUN
# ---------------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )