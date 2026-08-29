// const input = document.getElementById("messageInput");
// const chatArea = document.getElementById("chatArea");
// const welcome = document.getElementById("welcome");


// /* -------------------------------------------------------
//    Send message
// ------------------------------------------------------- */

// async function sendMessage() {

//     const message = input.value.trim();

//     if (!message) {
//         return;
//     }

//     // Remove welcome screen
//     if (welcome) {
//         welcome.remove();
//     }

//     // User message
//     addMessage(message, "user");

//     input.value = "";

//     // Loading message
//     const loading = addMessage(
//         "Thinking...",
//         "bot"
//     );

//     try {

//         const response = await fetch("/chat", {

//             method: "POST",

//             headers: {
//                 "Content-Type": "application/json"
//             },

//             body: JSON.stringify({
//                 message: message
//             })
//         });


//         const data = await response.json();

//         loading.remove();

//         // Bot response
//         addMessage(
//             data.reply,
//             "bot"
//         );


//         // College cards
//         if (data.colleges && data.colleges.length > 0) {

//             addCollegeResults(
//                 data.colleges
//             );
//         }

//     }

//     catch (error) {

//         loading.remove();

//         addMessage(
//             "❌ Sorry, something went wrong. Please try again.",
//             "bot"
//         );

//         console.error(error);
//     }
// }


// /* -------------------------------------------------------
//    Add message
// ------------------------------------------------------- */

// function addMessage(text, type) {

//     const message = document.createElement("div");

//     message.className =
//         "message " + type;


//     const bubble = document.createElement("div");

//     bubble.className =
//         "message-bubble";


//     bubble.innerHTML = text;


//     message.appendChild(bubble);

//     chatArea.appendChild(message);

//     scrollToBottom();

//     return message;
// }


// /* -------------------------------------------------------
//    College results
// ------------------------------------------------------- */

// function addCollegeResults(colleges) {

//     const container =
//         document.createElement("div");

//     container.className =
//         "college-results";


//     colleges.forEach(college => {

//         const card =
//             document.createElement("div");

//         card.className =
//             "college-card";


//         card.innerHTML = `

//             <h3>
//                 🎓 ${escapeHTML(college.name)}
//             </h3>

//             <div class="college-info">

//                 <div class="info-item">
//                     <span>College Code</span>
//                     ${escapeHTML(college.code)}
//                 </div>

//                 <div class="info-item">
//                     <span>District</span>
//                     ${escapeHTML(college.district)}
//                 </div>

//                 <div class="info-item">
//                     <span>Branch</span>
//                     ${escapeHTML(college.branch)}
//                 </div>

//                 <div class="info-item">
//                     <span>Cutoff</span>
//                     ${escapeHTML(college.cutoff)}
//                 </div>

//             </div>
//         `;


//         container.appendChild(card);

//     });


//     chatArea.appendChild(container);

//     scrollToBottom();
// }


// /* -------------------------------------------------------
//    Quick suggestion
// ------------------------------------------------------- */

// function useSuggestion(text) {

//     input.value = text;

//     sendMessage();
// }


// /* -------------------------------------------------------
//    New chat
// ------------------------------------------------------- */

// function newChat() {

//     location.reload();

// }


// /* -------------------------------------------------------
//    Enter key
// ------------------------------------------------------- */

// input.addEventListener(
//     "keydown",
//     function(event) {

//         if (event.key === "Enter") {

//             event.preventDefault();

//             sendMessage();
//         }

//     }
// );


// /* -------------------------------------------------------
//    Scroll
// ------------------------------------------------------- */

// function scrollToBottom() {

//     chatArea.scrollTop =
//         chatArea.scrollHeight;

// }


// /* -------------------------------------------------------
//    Security
// ------------------------------------------------------- */

// function escapeHTML(value) {

//     const div =
//         document.createElement("div");

//     div.textContent =
//         value ?? "";

//     return div.innerHTML;
// }

const input = document.getElementById("messageInput");
const chatArea = document.getElementById("chatArea");
const welcome = document.getElementById("welcome");


/* -------------------------------------------------------
   Send message
------------------------------------------------------- */

async function sendMessage() {

    const message = input.value.trim();

    if (!message) {
        return;
    }

    // Remove welcome screen
    if (welcome) {
        welcome.remove();
    }

    // Show user message
    addMessage(message, "user");

    input.value = "";

    // Loading message
    const loading = addMessage(
        "Thinking...",
        "bot"
    );

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })
        });


        if (!response.ok) {
            throw new Error("Server error");
        }


        const data = await response.json();


        // Remove loading
        loading.remove();


        // Show bot response
        addMessage(
            data.reply,
            "bot"
        );


        // Show college cards
        if (
            data.colleges &&
            data.colleges.length > 0
        ) {

            addCollegeResults(
                data.colleges
            );
        }

    }

    catch (error) {

        loading.remove();

        addMessage(
            "❌ Sorry, something went wrong. Please try again.",
            "bot"
        );

        console.error(error);
    }
}


/* -------------------------------------------------------
   Add message
------------------------------------------------------- */

function addMessage(text, type) {

    const message = document.createElement("div");

    message.className =
        "message " + type;


    const bubble = document.createElement("div");

    bubble.className =
        "message-bubble";


    bubble.innerHTML = text;


    message.appendChild(bubble);

    chatArea.appendChild(message);

    scrollToBottom();

    return message;
}


/* -------------------------------------------------------
   College results
------------------------------------------------------- */

function addCollegeResults(colleges) {

    const container =
        document.createElement("div");

    container.className =
        "college-results";


    colleges.forEach(college => {

        const card =
            document.createElement("div");

        card.className =
            "college-card";


        card.innerHTML = `

            <h3>
                🎓 ${escapeHTML(college.name)}
            </h3>

            <div class="college-info">

                <div class="info-item">
                    <span>College Code</span>
                    ${escapeHTML(college.code)}
                </div>

                <div class="info-item">
                    <span>District</span>
                    ${escapeHTML(college.district)}
                </div>

                <div class="info-item">
                    <span>Branch</span>
                    ${escapeHTML(college.branch)}
                </div>

                <div class="info-item">
                    <span>Cutoff</span>
                    ${escapeHTML(college.cutoff)}
                </div>

            </div>
        `;


        container.appendChild(card);

    });


    chatArea.appendChild(container);

    scrollToBottom();
}


/* -------------------------------------------------------
   Quick suggestion
------------------------------------------------------- */

function useSuggestion(text) {

    input.value = text;

    sendMessage();
}


/* -------------------------------------------------------
   NEW CHAT
   IMPORTANT: Clear Flask session
------------------------------------------------------- */

async function newChat() {

    try {

        await fetch("/new-chat", {
            method: "POST"
        });

    }

    catch (error) {

        console.error(
            "Could not clear chat session:",
            error
        );
    }


    // Reload page
    window.location.reload();
}


/* -------------------------------------------------------
   Enter key
------------------------------------------------------- */

input.addEventListener(
    "keydown",
    function(event) {

        if (event.key === "Enter") {

            event.preventDefault();

            sendMessage();
        }

    }
);


/* -------------------------------------------------------
   Scroll
------------------------------------------------------- */

function scrollToBottom() {

    chatArea.scrollTop =
        chatArea.scrollHeight;
}


/* -------------------------------------------------------
   Security
------------------------------------------------------- */

function escapeHTML(value) {

    const div =
        document.createElement("div");

    div.textContent =
        value ?? "";

    return div.innerHTML;
}