
async function sendMessage() {

    const input = document.getElementById("userMessage");
    const chatMessages = document.getElementById("chatMessages");

    const message = input.value.trim();

    // Check empty message
    if (!message) {
        return;
    }

    // Create user message safely
    const userDiv = document.createElement("div");
    userDiv.className = "user-message";
    userDiv.textContent = message;

    chatMessages.appendChild(userDiv);

    // Clear input
    input.value = "";

    // Scroll to latest message
    chatMessages.scrollTop = chatMessages.scrollHeight;

    // Create temporary loading message
    const loadingDiv = document.createElement("div");
    loadingDiv.className = "bot-message";
    loadingDiv.style.whiteSpace = "pre-wrap";
    loadingDiv.textContent = "Thinking...";

    chatMessages.appendChild(loadingDiv);

    try {

        // Send message to Flask API
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        // Check API response
        if (!response.ok || !data.success) {
            throw new Error(
                data.message || "Unable to get a response."
            );
        }

        // Display bot response safely
        loadingDiv.textContent = data.reply || "No response received.";

    } catch (error) {

        console.error("Chatbot error:", error);

        loadingDiv.textContent =
            "Sorry, something went wrong. Please try again.";

    }

    // Scroll to latest message
    chatMessages.scrollTop = chatMessages.scrollHeight;
}
