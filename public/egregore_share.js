/**
 * Zoth Egregore shareable deliberation links (pure, no DOM).
 *
 * Encodes the workbench preset + mode into a shareable query string
 * (?preset=&mode=) and parses it back with strict allowlists.
 * Prefill only — never convenes, never dispatches, never touches keys.
 *
 * UMD: works as window.EgregoreShare in the browser and as a CommonJS
 * module under node for unit tests.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.EgregoreShare = factory();
  }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var PRESETS = ['consensus', 'design', 'security', 'motion'];
  var MODES = ['auto', 'probe', '50', '256', '1000'];

  function parseEgregoreView(search) {
    var p;
    try {
      p = new URLSearchParams(search || '');
    } catch (e) {
      return null;
    }
    var out = {};
    if (p.has('preset')) {
      var s = p.get('preset');
      if (PRESETS.indexOf(s) >= 0) out.preset = s;
    }
    if (p.has('mode')) {
      var m = p.get('mode');
      if (MODES.indexOf(m) >= 0) out.mode = m;
    }
    return Object.keys(out).length ? out : null;
  }

  function buildEgregoreQuery(o) {
    var p = new URLSearchParams();
    o = o || {};
    if (PRESETS.indexOf(o.preset) >= 0) p.set('preset', o.preset);
    if (MODES.indexOf(o.mode) >= 0) p.set('mode', o.mode);
    return p.toString() ? '?' + p.toString() : '';
  }

  return {
    PRESETS: PRESETS,
    MODES: MODES,
    parseEgregoreView: parseEgregoreView,
    buildEgregoreQuery: buildEgregoreQuery
  };
}));
