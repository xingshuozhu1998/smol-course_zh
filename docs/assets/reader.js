const chapters = document.querySelector("#chapters");
const menu = document.querySelector("#menu");
const search = document.querySelector("#search");
const groups = [...chapters.querySelectorAll("details")];
let previousOpen = null;
search.addEventListener("input", () => {
  const needle = search.value.trim().toLowerCase();
  if (needle && !previousOpen) previousOpen = groups.map((group) => group.open);
  let total = 0;
  groups.forEach((group, i) => {
    const groupMatch = group
      .querySelector("summary")
      .textContent.toLowerCase()
      .includes(needle);
    let matches = 0;
    group.querySelectorAll("[data-lesson]").forEach((link) => {
      link.hidden =
        !groupMatch && !link.textContent.toLowerCase().includes(needle);
      if (!link.hidden) matches++;
    });
    group.hidden = !matches;
    group.open = needle ? Boolean(matches) : (previousOpen?.[i] ?? group.open);
    total += matches;
  });
  if (!needle) previousOpen = null;
  document.querySelector("#empty").hidden = total > 0;
});
function setMenu(open) {
  chapters.classList.toggle("open", open);
  menu.setAttribute("aria-expanded", String(open));
}
menu.addEventListener("click", () =>
  setMenu(!chapters.classList.contains("open")),
);
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && chapters.classList.contains("open")) {
    setMenu(false);
    menu.focus();
  }
});
document.querySelector("main").addEventListener("click", () => setMenu(false));
const anchors = [...document.querySelectorAll(".outline a")];
const observer = new IntersectionObserver(
  (entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting)
        anchors.forEach((link) =>
          link.classList.toggle(
            "current",
            decodeURIComponent(link.hash.slice(1)) === entry.target.id,
          ),
        );
    }
  },
  { rootMargin: "-8% 0px -65% 0px" },
);
anchors.forEach((link) =>
  observer.observe(
    document.getElementById(decodeURIComponent(link.hash.slice(1))),
  ),
);
