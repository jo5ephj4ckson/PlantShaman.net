/* Contact form: sends name, email, subject and message through Web3Forms.
   Same provider and public browser key as the PSNet store contact form. */

// Web3Forms access keys are public and meant for browser-side use.
const WEB3FORMS_ACCESS_KEY = "74f22896-e319-4eaa-89fb-d66b7134bef3";
const WEB3FORMS_ENDPOINT = "https://api.web3forms.com/submit";

export function initContactForm() {
  const form = document.getElementById("contact-form");
  if (!form) return;

  const button = form.querySelector("button[type=\"submit\"]");
  const buttonLabel = button ? button.innerHTML : "";
  const status = document.getElementById("contact-status");
  const formAvailable = WEB3FORMS_ACCESS_KEY.length > 0;

  function showStatus(kind, text) {
    if (!status) return;
    status.hidden = false;
    status.className = `form-status ${kind}`;
    status.setAttribute("role", kind === "error" ? "alert" : "status");
    status.textContent = text;
  }

  if (!formAvailable) {
    if (button) {
      button.disabled = true;
      button.textContent = "Form unavailable";
    }
    showStatus("error", "The email form is not available right now. Please try again later.");
    return;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (button && button.disabled) return;

    const data = new FormData(form);

    // Honeypot: real visitors never see or fill this field.
    if (data.get("botcheck")) {
      form.reset();
      showStatus("sent", "Message sent. Thank you. We will reply by email.");
      return;
    }

    const name = String(data.get("name") ?? "").trim();
    const email = String(data.get("email") ?? "").trim();
    const topic = String(data.get("subject") ?? "").trim();
    const message = String(data.get("message") ?? "").trim();

    if (button) {
      button.disabled = true;
      button.textContent = "Sending…";
    }
    if (status) status.hidden = true;

    try {
      const response = await fetch(WEB3FORMS_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({
          access_key: WEB3FORMS_ACCESS_KEY,
          subject: `Play Plant Shaman Online: ${topic}`.slice(0, 200),
          from_name: "Play Plant Shaman Online",
          name,
          email,
          subject_line: topic,
          message,
          botcheck: false,
        }),
      });
      const result = await response.json().catch(() => null);
      if (!response.ok || !result?.success) throw new Error("Contact form provider rejected the message.");
      form.reset();
      showStatus("sent", "Message sent. Thank you. We will reply by email.");
    } catch {
      showStatus("error", "Your message did not send. Please check your connection and try again.");
    } finally {
      if (button) {
        button.disabled = false;
        button.innerHTML = buttonLabel;
      }
    }
  });
}
