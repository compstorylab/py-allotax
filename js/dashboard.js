// The chart code that Python runs (see src/py_allotax/render.py).
//
// `npm run build` bundles this file, Svelte and allotaxonometer-ui into
// src/py_allotax/dashboard.bundle.js, which ships inside the Python package.
import { Dashboard } from 'allotaxonometer-ui/ssr';
import { render } from 'svelte/server';
import { dependencies } from './package.json';

// Versions used by the interactive view, so it matches the static chart.
globalThis.versions = dependencies;

// Takes the plot data as a JSON string and returns the dashboard as HTML.
globalThis.renderDashboard = (plotDataJson) => {
  const props = JSON.parse(plotDataJson);
  // JSON cannot carry Infinity, so Python sends it as a string.
  if (props.alpha === 'Infinity') props.alpha = Infinity;
  return render(Dashboard, { props }).body;
};
