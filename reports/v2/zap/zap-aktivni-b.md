# ZAP aktivni scan B (prijavljen kao administrator) - v2

ZAP by [Checkmarx](https://checkmarx.com/).


## Summary of Alerts

| Risk Level | Number of Alerts |
| --- | --- |
| High | 0 |
| Medium | 0 |
| Low | 0 |
| Informational | 4 |




## Insights

| Level | Reason | Site | Description | Statistic |
| --- | --- | --- | --- | --- |
| Medium | Exceeded High | https://nginx | Percentage of responses with status code 4xx | 91 % |
| Low | Warning |  | ZAP warnings logged - see the zap.log file for details | 2    |
| Info | Informational | http://nginx | Percentage of responses with status code 3xx | 100 % |
| Info | Informational | https://nginx | Percentage of responses with status code 2xx | 8 % |
| Info | Informational | https://nginx | Percentage of responses with status code 3xx | 1 % |
| Info | Informational | https://nginx | Percentage of responses with status code 5xx | 1 % |
| Info | Informational | https://nginx | Percentage of endpoints with content type text/css | 2 % |
| Info | Informational | https://nginx | Percentage of endpoints with content type text/html | 97 % |
| Info | Informational | https://nginx | Percentage of endpoints with method GET | 58 % |
| Info | Informational | https://nginx | Percentage of endpoints with method POST | 41 % |
| Info | Informational | https://nginx | Count of total endpoints | 36    |







## Alerts

| Name | Risk Level | Number of Instances |
| --- | --- | --- |
| Authentication Request Identified | Informational | 1 |
| Re-examine Cache-control Directives | Informational | Systemic |
| Session Management Response Identified | Informational | 29 |
| User Agent Fuzzer | Informational | Systemic |




## Alert Detail



### [ Authentication Request Identified ](https://www.zaproxy.org/docs/alerts/10111/)



##### Informational (Low)

### Description

The given request has been identified as an authentication request. The 'Other Info' field contains a set of key=value lines which identify any relevant fields. If the request is in a context which has an Authentication Method set to "Auto-Detect" then this rule will change the authentication to match the request identified.

* URL: https://nginx/admin/korisnici/novi
  * Node Name: `https://nginx/admin/korisnici/novi ()(csrf_token,password,role,username)`
  * Method: `POST`
  * Parameter: `username`
  * Attack: ``
  * Evidence: `password`
  * Other Info: `userParam=username
userValue=ZAP
passwordParam=password
referer=https://nginx/admin/korisnici/novi
csrfToken=csrf_token`


Instances: 1

### Solution

This is an informational alert rather than a vulnerability and so there is nothing to fix.

### Reference


* [ https://www.zaproxy.org/docs/desktop/addons/authentication-helper/auth-req-id/ ](https://www.zaproxy.org/docs/desktop/addons/authentication-helper/auth-req-id/)



#### Source ID: 3

### [ Re-examine Cache-control Directives ](https://www.zaproxy.org/docs/alerts/10015/)



##### Informational (Low)

### Description

The cache-control header has not been set properly or is missing, allowing the browser and proxies to cache content. For static assets like css, js, or image files this might be intended, however, the resources should be reviewed to ensure that no sensitive content will be cached.

* URL: https://nginx/admin/korisnici
  * Node Name: `https://nginx/admin/korisnici`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/projekti/1
  * Node Name: `https://nginx/projekti/1`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/projekti/3
  * Node Name: `https://nginx/projekti/3`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/projekti/4
  * Node Name: `https://nginx/projekti/4`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/projekti/novi
  * Node Name: `https://nginx/projekti/novi`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``

Instances: Systemic


### Solution

For secure content, ensure the cache-control HTTP header is set with "no-cache, no-store, must-revalidate". If an asset should be cached consider setting the directives "public, max-age, immutable".

### Reference


* [ https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html#web-content-caching ](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html#web-content-caching)
* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control)
* [ https://grayduck.mn/2021/09/13/cache-control-recommendations/ ](https://grayduck.mn/2021/09/13/cache-control-recommendations/)


#### CWE Id: [ 525 ](https://cwe.mitre.org/data/definitions/525.html)


#### WASC Id: 13

#### Source ID: 3

### [ Session Management Response Identified ](https://www.zaproxy.org/docs/alerts/10112/)



##### Informational (Medium)

### Description

The given response has been identified as containing a session management token. The 'Other Info' field contains a set of header tokens that can be used in the Header Based Session Management Method. If the request is in a context which has a Session Management Method set to "Auto-Detect" then this rule will change the session management to use the tokens identified.

* URL: https://nginx/admin/korisnici/1/uredi
  * Node Name: `https://nginx/admin/korisnici/1/uredi`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/2/uredi
  * Node Name: `https://nginx/admin/korisnici/2/uredi`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/3/uredi
  * Node Name: `https://nginx/admin/korisnici/3/uredi`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/novi
  * Node Name: `https://nginx/admin/korisnici/novi`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/1
  * Node Name: `https://nginx/projekti/1`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/1/uredi
  * Node Name: `https://nginx/projekti/1/uredi`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/2/uredi
  * Node Name: `https://nginx/projekti/2/uredi`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/3/uredi
  * Node Name: `https://nginx/projekti/3/uredi`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/4/uredi
  * Node Name: `https://nginx/projekti/4/uredi`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/5
  * Node Name: `https://nginx/projekti/5`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/5/uredi
  * Node Name: `https://nginx/projekti/5/uredi`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/pretraga%3Fq
  * Node Name: `https://nginx/projekti/pretraga (q)`
  * Method: `GET`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/1/uredi
  * Node Name: `https://nginx/admin/korisnici/1/uredi ()(csrf_token,is_active,password,role)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/2/uredi
  * Node Name: `https://nginx/admin/korisnici/2/uredi ()(csrf_token,is_active,password,role)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/3/uredi
  * Node Name: `https://nginx/admin/korisnici/3/uredi ()(csrf_token,is_active,password,role)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/novi
  * Node Name: `https://nginx/admin/korisnici/novi ()(csrf_token,password,role,username)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/1/dokumenti
  * Node Name: `https://nginx/projekti/1/dokumenti ()(csrf_token,file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/1/uredi
  * Node Name: `https://nginx/projekti/1/uredi ()(client_id,csrf_token,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/2/dokumenti
  * Node Name: `https://nginx/projekti/2/dokumenti ()(csrf_token,file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/2/uredi
  * Node Name: `https://nginx/projekti/2/uredi ()(client_id,csrf_token,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/3/dokumenti
  * Node Name: `https://nginx/projekti/3/dokumenti ()(csrf_token,file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/3/uredi
  * Node Name: `https://nginx/projekti/3/uredi ()(client_id,csrf_token,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/4/dokumenti
  * Node Name: `https://nginx/projekti/4/dokumenti ()(csrf_token,file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/4/uredi
  * Node Name: `https://nginx/projekti/4/uredi ()(client_id,csrf_token,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/5/dokumenti
  * Node Name: `https://nginx/projekti/5/dokumenti ()(csrf_token,file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/5/uredi
  * Node Name: `https://nginx/projekti/5/uredi ()(client_id,csrf_token,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/novi
  * Node Name: `https://nginx/projekti/novi ()(client_id,csrf_token,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/4/uredi
  * Node Name: `https://nginx/projekti/4/uredi ()(client_id,csrf_token,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/novi
  * Node Name: `https://nginx/projekti/novi ()(client_id,csrf_token,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`


Instances: 29

### Solution

This is an informational alert rather than a vulnerability and so there is nothing to fix.

### Reference


* [ https://www.zaproxy.org/docs/desktop/addons/authentication-helper/session-mgmt-id/ ](https://www.zaproxy.org/docs/desktop/addons/authentication-helper/session-mgmt-id/)



#### Source ID: 3

### [ User Agent Fuzzer ](https://www.zaproxy.org/docs/alerts/10104/)



##### Informational (Medium)

### Description

Check for differences in response based on fuzzed User Agent (eg. mobile sites, access as a Search Engine Crawler). Compares the response statuscode and the hashcode of the response body with the original response.

* URL: https://nginx/admin/korisnici/1/uredi
  * Node Name: `https://nginx/admin/korisnici/1/uredi ()(csrf_token,is_active,password,role)`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1)`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/admin/korisnici/1/uredi
  * Node Name: `https://nginx/admin/korisnici/1/uredi ()(csrf_token,is_active,password,role)`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 6.0)`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/admin/korisnici/1/uredi
  * Node Name: `https://nginx/admin/korisnici/1/uredi ()(csrf_token,is_active,password,role)`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 8.0; Windows NT 6.1)`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/admin/korisnici/1/uredi
  * Node Name: `https://nginx/admin/korisnici/1/uredi ()(csrf_token,is_active,password,role)`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/5.0 (Windows NT 10.0; Trident/7.0; rv:11.0) like Gecko`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/admin/korisnici/1/uredi
  * Node Name: `https://nginx/admin/korisnici/1/uredi ()(csrf_token,is_active,password,role)`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/75.0.3739.0 Safari/537.36 Edg/75.0.109.0`
  * Evidence: ``
  * Other Info: ``

Instances: Systemic


### Solution



### Reference


* [ https://owasp.org/projects/web-security-testing-guide ](https://owasp.org/projects/web-security-testing-guide)



#### Source ID: 1


