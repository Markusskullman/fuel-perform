# Fuel Perform 0.7

Serve the repository root over HTTPS on the existing app origin. Keep the existing path so installed clients can update the service worker. Close all old tabs and reopen after deployment. Local records use fuel-perform-v1. No migration or access key reset is required.

## Meal assistant

Food Log accepts Swedish or English amounts, for example “1,5 dl havregryn och 150 g lätt kvarg”. Local matching uses a small character trigram nearest-neighbour classifier. Check all matches and estimates before logging. Use grams for unknown densities and specify cooked or dry rice. Recipe builder uses exact ingredient names and cooked yield.

Estimate with device AI appears only when the browser reports an available LanguageModel. For other devices use the ChatGPT prompt and paste back the JSON reply. No account keys are sent to a model. Estimates require review.

## Schedule

In Fuel, select a date, 24-hour time, recipe and portion count. Plans are snapshots in days[date].plans. Log now moves a plan to foods. Cancel removes only the planned meal. Targets and remaining logged energy use consumed foods. The schedule shows energy after planned meals.

## Verification

Run node tests/nutrition.cjs. With Python Playwright and Chrome installed run python tests/mobile.py. Install Playwright WebKit and set ENGINE=webkit for the second browser. Tests intercept network requests and use synthetic records. Before rollout check read-only Garmin refresh and cloud status on the existing device. Resolve any conflict before downloading, which replaces local data and saves one local backup.
