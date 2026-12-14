/* Affiche la criticité uniquement lorsqu'une anomalie est signalée. */
(function () {
    'use strict';

    var form = document.querySelector('[data-inspection-form]');
    if (!form) {
        return;
    }

    var anomalyField = form.querySelector('#id_anomaly');
    var criticalityField = form.querySelector('[data-criticality-field]');
    var criticalitySelect = form.querySelector('#id_criticality');

    if (!anomalyField || !criticalityField || !criticalitySelect) {
        return;
    }

    function syncCriticality() {
        var hasAnomaly = anomalyField.value.trim().length > 0;

        if (!hasAnomaly && criticalityField.contains(document.activeElement)) {
            anomalyField.focus();
        }

        criticalityField.hidden = !hasAnomaly;
        criticalitySelect.setAttribute('aria-required', hasAnomaly ? 'true' : 'false');
    }

    anomalyField.addEventListener('input', syncCriticality);
    syncCriticality();
})();
