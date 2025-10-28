// Configuración (debe coincidir con WIDTH, HEIGHT en los scripts Python)
const WIDTH = 100;
const HEIGHT = 50;

function renderSpots(spots) {
  const wrapper = document.getElementById('canvasWrapper');
  // Clear existing
  Array.from(wrapper.querySelectorAll('.spot')).forEach(e => e.remove());

  if (!spots || spots.length === 0) return;

  // Compute bounding box of all spots
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  spots.forEach(s => {
    minX = Math.min(minX, s.x);
    minY = Math.min(minY, s.y);
    maxX = Math.max(maxX, s.x + WIDTH);
    maxY = Math.max(maxY, s.y + HEIGHT);
  });

  const layoutW = maxX - minX;
  const layoutH = maxY - minY;

  // Size the wrapper to the bounding box
  wrapper.style.width = layoutW + 'px';
  wrapper.style.height = layoutH + 'px';

  // Position the wrapper in its host (host is centered by CSS)
  // Render spots translated so minX/minY -> 0
  spots.forEach(s => {
    const div = document.createElement('div');
    div.classList.add('spot');
    div.classList.add(s.state === 'occupied' ? 'occupied' : 'free');
    div.style.left = (s.x - minX) + 'px';
    div.style.top = (s.y - minY) + 'px';
    div.style.width = WIDTH + 'px';
    div.style.height = HEIGHT + 'px';

    const label = document.createElement('div');
    label.className = 'spotLabel';
    label.textContent = s.id;
    div.appendChild(label);

    div.title = `id:${s.id} state:${s.state}`;
    wrapper.appendChild(div);
  });
}

async function load() {
  try {
    const resp = await fetch('/api/positions');
    const spots = await resp.json();
    renderSpots(spots);
  } catch (e) {
    console.error('Error cargando posiciones', e);
  }
}

load();
// refrescar cada 3 seg
setInterval(load, 3000);
