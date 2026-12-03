// Owner: Person C. Mock answers from docs/fixtures (VITE_USE_MOCKS=1).
import dashboard from '@fixtures/cockpit/dashboard.json'
import listAlerts from '@fixtures/cockpit/list_alerts.json'
import acknowledgeAlert from '@fixtures/cockpit/acknowledge_alert.json'
import pushReading from '@fixtures/cockpit/push_reading.json'
import itinerary from '@fixtures/cockpit/itinerary.json'
import cockpitSummary from '@fixtures/cockpit/summary.json'
import listTasks from '@fixtures/missions/list_tasks.json'
import getTask from '@fixtures/missions/get_task.json'
import completeTask from '@fixtures/missions/complete_task.json'
import packStatus from '@fixtures/missions/pack_status.json'
import updatePackItem from '@fixtures/missions/update_pack_item.json'
import missionsSummary from '@fixtures/missions/summary.json'
import getTest from '@fixtures/vigilance/get_test.json'
import submitTest from '@fixtures/vigilance/submit_test.json'
import hqReport from '@fixtures/vigilance/hq_report.json'
import vigilanceSummary from '@fixtures/vigilance/summary.json'

const GET = [
  [/^\/api\/summary\/$/, { cockpit: cockpitSummary, missions: missionsSummary, vigilance: vigilanceSummary }],
  [/^\/api\/cockpit\/$/, dashboard],
  [/^\/api\/cockpit\/alertes\/$/, listAlerts],
  [/^\/api\/cockpit\/itineraire\/$/, itinerary],
  [/^\/api\/missions\/$/, listTasks],
  [/^\/api\/missions\/\d+\/$/, getTask],
  [/^\/api\/sortie\/$/, packStatus],
  [/^\/api\/vigilance\/$/, getTest],
  [/^\/api\/qg\/$/, hqReport],
]

const POST = [
  [/^\/api\/cockpit\/alertes\/\d+\/$/, acknowledgeAlert],
  [/^\/api\/cockpit\/capteurs\/$/, pushReading],
  [/^\/api\/missions\/\d+\/$/, completeTask],
  [/^\/api\/sortie\/$/, updatePackItem],
  [/^\/api\/vigilance\/$/, submitTest],
]

function find(table, path) {
  const clean = path.split('?')[0]
  const hit = table.find(([re]) => re.test(clean))
  if (!hit) throw new Error(`Pas de mock pour ${path}`)
  return structuredClone(hit[1])
}

export async function mockGet(path) {
  return find(GET, path)
}

export async function mockPost(path) {
  return find(POST, path)
}
