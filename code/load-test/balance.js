import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const PROFILE = __ENV.PROFILE || 'ramp';
const CUSTOMERS = 5000000;

const profiles = {
  fixed: {
    fixed: {
      executor: 'constant-vus',
      vus: 20,
      duration: '1m',
    },
  },
  ramp: {
    ramp: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '30s', target: 20 },
        { duration: '1m', target: 50 },
        { duration: '30s', target: 0 },
      ],
      gracefulRampDown: '10s',
    },
  },
  rate: {
    rate: {
      executor: 'constant-arrival-rate',
      rate: 200,
      timeUnit: '1s',
      duration: '1m',
      preAllocatedVUs: 50,
      maxVUs: 200,
    },
  },
};

export const options = {
  scenarios: profiles[PROFILE],
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: [
      { threshold: 'p(95)<200', abortOnFail: false },
      'p(99)<500',
    ],
    'http_req_duration{route:balance}': ['p(95)<200'],
  },
  summaryTrendStats: ['avg', 'min', 'med', 'p(90)', 'p(95)', 'p(99)', 'max'],
};

export default function () {
  const customerId = Math.floor(Math.random() * CUSTOMERS) + 1;
  const res = http.get(`${BASE_URL}/customers/${customerId}/balance`, {
    tags: { route: 'balance' },
  });
  check(res, {
    'status is 200': (r) => r.status === 200,
  });
  sleep(0.1);
}
