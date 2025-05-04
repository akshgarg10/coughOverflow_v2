import http from 'k6/http'; 
import { sleep, check } from 'k6'; 
 
export const options = { 
 stages: [ 
   { target: 1000, duration: '1m' }, 
   { target: 2500, duration: '5m' }, 
 ], 
}; 
 
export default function () { 
 const res = http.get('http://coughoverflow-1002405839.us-east-1.elb.amazonaws.com/api/v1/health'); 
 check(res, { 'status was 200': (r) => r.status == 200 }); 
 sleep(1); 
}