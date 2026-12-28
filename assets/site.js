(() => {
  const menuButton = document.querySelector("[data-menu-toggle]");
  const menu = document.querySelector("[data-menu]");

  if (menuButton && menu) {
    menuButton.addEventListener("click", () => {
      const isExpanded = menuButton.getAttribute("aria-expanded") === "true";
      menuButton.setAttribute("aria-expanded", String(!isExpanded));
      menu.classList.toggle("is-open", !isExpanded);
    });
  }

  const search = document.querySelector("[data-post-search]");
  const cards = Array.from(document.querySelectorAll("[data-post-card]"));
  const filters = Array.from(document.querySelectorAll("[data-category-filter]"));
  const resultCount = document.querySelector("[data-result-count]");
  const noResults = document.querySelector("[data-no-results]");
  let activeCategory = "all";

  function filterPosts() {
    if (!search) return;
    const query = search.value.trim().toLocaleLowerCase();
    let visible = 0;

    cards.forEach((card) => {
      const matchesQuery = card.dataset.searchText.includes(query);
      const matchesCategory = activeCategory === "all" || card.dataset.category === activeCategory;
      const shouldShow = matchesQuery && matchesCategory;
      card.hidden = !shouldShow;
      if (shouldShow) visible += 1;
    });

    if (resultCount) {
      resultCount.textContent = `${visible} ${visible === 1 ? "story" : "stories"}`;
    }
    if (noResults) noResults.hidden = visible !== 0;
  }

  if (search) {
    search.addEventListener("input", filterPosts);
    filters.forEach((filter) => {
      filter.addEventListener("click", () => {
        activeCategory = filter.dataset.categoryFilter;
        filters.forEach((item) => item.setAttribute("aria-pressed", String(item === filter)));
        filterPosts();
      });
    });
  }

  document.querySelectorAll("[data-copy-link]").forEach((button) => {
    button.addEventListener("click", async () => {
      const status = document.querySelector("[data-copy-status]");
      try {
        await navigator.clipboard.writeText(window.location.href);
        button.textContent = "Link copied";
        if (status) status.textContent = "Article link copied to clipboard.";
      } catch {
        if (status) status.textContent = "Copy is unavailable here. Use your browser address bar to copy this page.";
      }
    });
  });
})();
