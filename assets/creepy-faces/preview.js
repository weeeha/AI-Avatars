(() => {
  const params = new URLSearchParams(location.search);
  if (params.get('pack') !== 'creepy-faces') return;

  document.documentElement.style.colorScheme = 'dark';
  for (const link of document.querySelectorAll('a[href="../../index.html"]')) {
    link.href = '../../creepy.html';
    link.textContent = 'Creepy AI Faces';
  }

  const stage = document.querySelector('.fragment-stage');
  const face = params.get('face');
  if (!stage || !['fragment', 'third-eye'].includes(face)) return;

  // Both canvases must stay mounted. The shared renderer uses their order to
  // assign eye textures and gaze targets, including in the comparison view.
  const title = face === 'third-eye' ? 'Third Eye' : 'Fragment';
  document.title = title + ' · Creepy AI Faces';
  document.querySelector('.page-title').textContent = title;
  document.querySelector('#fragment-voice-note').textContent = 'Synthetic voice';
  for (const figure of stage.querySelectorAll('figure')) {
    figure.hidden = figure.id !== face;
    figure.querySelector('figcaption').hidden = true;
  }
  stage.style.gridTemplateColumns = '1fr';
  stage.parentElement.prepend(stage, document.querySelector('#fragment-status'));
})();
