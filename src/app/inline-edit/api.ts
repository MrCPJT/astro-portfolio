/** Shared plumbing for the inline editor and comment overlays. */

const ON_KEY = "inline-edit:on";

export const isOn = () => localStorage.getItem(ON_KEY) === "1";

export const setOn = (on: boolean) => {
  localStorage.setItem(ON_KEY, on ? "1" : "0");
  document.documentElement.classList.toggle("ie-on", on);
};

export async function call<T>(route: string, body: object): Promise<T> {
  const res = await fetch(`/__inline-edit${route}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Inline-Edit": "1" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error ?? res.statusText);
  return data as T;
}

/** A short-lived message beside the toolbar button. */
export function message(text: string, error = false) {
  const bar = document.querySelector(".ie-bar");
  if (!bar) return;
  bar.querySelector(".ie-msg")?.remove();

  const msg = document.createElement("span");
  msg.className = "ie-msg";
  msg.textContent = text;
  if (error) msg.dataset.error = "";
  bar.append(msg);
  setTimeout(() => msg.remove(), error ? 6000 : 2500);
}
