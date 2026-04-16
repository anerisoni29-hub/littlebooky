let currentPageIndex = 0;

function getPages() {
  return Array.from(document.querySelectorAll('#flipbook .page'));
}

function syncReaderUi() {
  const pages = getPages();
  if (!pages.length) return;
}

function showPage(index) {
  const pages = getPages();
  if (!pages.length) return;
  if (index < 0) index = 0;
  if (index >= pages.length) index = pages.length - 1;
  currentPageIndex = index;
  pages.forEach((page, i) => page.classList.toggle('active', i === currentPageIndex));
  syncReaderUi();
}

function nextPage() {
  showPage(currentPageIndex + 1);
}

function prevPage() {
  showPage(currentPageIndex - 1);
}

window.nextPage = nextPage;
window.prevPage = prevPage;

document.addEventListener('DOMContentLoaded', () => {
  showPage(0);

  const input = document.getElementById('photoInput');
  const previewGrid = document.getElementById('previewGrid');

  if (input && previewGrid) {
    input.addEventListener('change', () => {
      previewGrid.innerHTML = '';
      const files = Array.from(input.files || []);
      files.forEach(file => {
        if (!file.type.startsWith('image/')) return;
        const reader = new FileReader();
        reader.onload = (e) => {
          const img = document.createElement('img');
          img.src = e.target.result;
          img.alt = file.name;
          previewGrid.appendChild(img);
        };
        reader.readAsDataURL(file);
      });
    });
  }

  const pageCountSelect = document.getElementById('pageCountSelect');
  const livePriceValue = document.getElementById('livePriceValue');
  const livePriceNote = document.getElementById('livePriceNote');

  function updateLivePrice() {
    if (!pageCountSelect || !livePriceValue || !livePriceNote) return;
    const pageCount = parseInt(pageCountSelect.value || '10', 10);
    const total = 499 + Math.max(0, pageCount - 6) * 35;
    livePriceValue.textContent = `₹${total}`;
    livePriceNote.textContent = `${pageCount} pages selected · ₹499 for 6 pages + ₹35 per extra page.`;
  }

  if (pageCountSelect) {
    pageCountSelect.addEventListener('change', updateLivePrice);
    updateLivePrice();
  }

  document.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowRight') nextPage();
    if (event.key === 'ArrowLeft') prevPage();
  });
});
