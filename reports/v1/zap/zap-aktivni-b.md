# ZAP aktivni scan B (prijavljen kao administrator) - v1

ZAP by [Checkmarx](https://checkmarx.com/).


## Summary of Alerts

| Risk Level | Number of Alerts |
| --- | --- |
| High | 2 |
| Medium | 1 |
| Low | 0 |
| Informational | 4 |




## Insights

| Level | Reason | Site | Description | Statistic |
| --- | --- | --- | --- | --- |
| Medium | Exceeded High | https://nginx | Percentage of responses with status code 4xx | 50 % |
| Low | Warning |  | ZAP warnings logged - see the zap.log file for details | 2    |
| Info | Informational | http://nginx | Percentage of responses with status code 3xx | 100 % |
| Info | Informational | https://nginx | Percentage of responses with status code 2xx | 15 % |
| Info | Informational | https://nginx | Percentage of responses with status code 3xx | 39 % |
| Info | Informational | https://nginx | Percentage of responses with status code 5xx | 1 % |
| Info | Informational | https://nginx | Percentage of endpoints with content type text/css | 2 % |
| Info | Informational | https://nginx | Percentage of endpoints with content type text/html | 97 % |
| Info | Informational | https://nginx | Percentage of endpoints with method GET | 57 % |
| Info | Informational | https://nginx | Percentage of endpoints with method POST | 42 % |
| Info | Informational | https://nginx | Count of total endpoints | 38    |







## Alerts

| Name | Risk Level | Number of Instances |
| --- | --- | --- |
| Cross Site Scripting (Reflected) | High | 7 |
| SQL Injection | High | 1 |
| Absence of Anti-CSRF Tokens | Medium | Systemic |
| Authentication Request Identified | Informational | 1 |
| Re-examine Cache-control Directives | Informational | Systemic |
| Session Management Response Identified | Informational | 32 |
| User Agent Fuzzer | Informational | Systemic |




## Alert Detail



### [ Cross Site Scripting (Reflected) ](https://www.zaproxy.org/docs/alerts/40012/)



##### High (Medium)

### Description

Cross-site Scripting (XSS) is an attack technique that involves echoing attacker-supplied code into a user's browser instance. A browser instance can be a standard web browser client, or a browser object embedded in a software product such as the browser within WinAmp, an RSS reader, or an email client. The code itself is usually written in HTML/JavaScript, but may also extend to VBScript, ActiveX, Java, Flash, or any other browser-supported technology.
When an attacker gets a user's browser to execute his/her code, the code will run within the security context (or zone) of the hosting web site. With this level of privilege, the code has the ability to read, modify and transmit any sensitive data accessible by the browser. A Cross-site Scripted user could have his/her account hijacked (cookie theft), their browser redirected to another location, or possibly shown fraudulent content delivered by the web site they are visiting. Cross-site Scripting attacks essentially compromise the trust relationship between a user and the web site. Applications utilizing browser object instances which load content from the file system may execute code under the local machine zone allowing for system compromise.

There are three types of Cross-site Scripting attacks: non-persistent, persistent and DOM-based.
Non-persistent attacks and DOM-based attacks require a user to either visit a specially crafted link laced with malicious code, or visit a malicious web page containing a web form, which when posted to the vulnerable site, will mount the attack. Using a malicious form will oftentimes take place when the vulnerable resource only accepts HTTP POST requests. In such a case, the form can be submitted automatically, without the victim's knowledge (e.g. by using JavaScript). Upon clicking on the malicious link or submitting the malicious form, the XSS payload will get echoed back and will get interpreted by the user's browser and execute. Another technique to send almost arbitrary requests (GET and POST) is by using an embedded client, such as Adobe Flash.
Persistent attacks occur when the malicious code is submitted to a web site where it's stored for a period of time. Examples of an attacker's favorite targets often include message board posts, web mail messages, and web chat software. The unsuspecting user is not required to interact with any additional site/link (e.g. an attacker site or a malicious link sent via email), just simply view the web page containing the code.

* URL: https://nginx/projekti/pretraga%3Fq=%253C%252Fh2%253E%253CscrIpt%253Ealert%25281%2529%253B%253C%252FscRipt%253E%253Ch2%253E
  * Node Name: `https://nginx/projekti/pretraga (q)`
  * Method: `GET`
  * Parameter: `q`
  * Attack: `</h2><scrIpt>alert(1);</scRipt><h2>`
  * Evidence: `</h2><scrIpt>alert(1);</scRipt><h2>`
  * Other Info: ``
* URL: https://nginx/projekti/1/uredi
  * Node Name: `https://nginx/projekti/1/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `description`
  * Attack: `</div><scrIpt>alert(1);</scRipt><div>`
  * Evidence: `</div><scrIpt>alert(1);</scRipt><div>`
  * Other Info: ``
* URL: https://nginx/projekti/2/uredi
  * Node Name: `https://nginx/projekti/2/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `description`
  * Attack: `</div><scrIpt>alert(1);</scRipt><div>`
  * Evidence: `</div><scrIpt>alert(1);</scRipt><div>`
  * Other Info: ``
* URL: https://nginx/projekti/3/uredi
  * Node Name: `https://nginx/projekti/3/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `description`
  * Attack: `</div><scrIpt>alert(1);</scRipt><div>`
  * Evidence: `</div><scrIpt>alert(1);</scRipt><div>`
  * Other Info: ``
* URL: https://nginx/projekti/4/uredi
  * Node Name: `https://nginx/projekti/4/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `description`
  * Attack: `</div><scrIpt>alert(1);</scRipt><div>`
  * Evidence: `</div><scrIpt>alert(1);</scRipt><div>`
  * Other Info: ``
* URL: https://nginx/projekti/5/uredi
  * Node Name: `https://nginx/projekti/5/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `description`
  * Attack: `</div><scrIpt>alert(1);</scRipt><div>`
  * Evidence: `</div><scrIpt>alert(1);</scRipt><div>`
  * Other Info: ``
* URL: https://nginx/projekti/novi
  * Node Name: `https://nginx/projekti/novi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `description`
  * Attack: `</div><scrIpt>alert(1);</scRipt><div>`
  * Evidence: `</div><scrIpt>alert(1);</scRipt><div>`
  * Other Info: ``


Instances: 7

### Solution

Phase: Architecture and Design
Use a vetted library or framework that does not allow this weakness to occur or provides constructs that make this weakness easier to avoid.
Examples of libraries and frameworks that make it easier to generate properly encoded output include Microsoft's Anti-XSS library, the OWASP ESAPI Encoding module, and Apache Wicket.

Phases: Implementation; Architecture and Design
Understand the context in which your data will be used and the encoding that will be expected. This is especially important when transmitting data between different components, or when generating outputs that can contain multiple encodings at the same time, such as web pages or multi-part mail messages. Study all expected communication protocols and data representations to determine the required encoding strategies.
For any data that will be output to another web page, especially any data that was received from external inputs, use the appropriate encoding on all non-alphanumeric characters.
Consult the XSS Prevention Cheat Sheet for more details on the types of encoding and escaping that are needed.

Phase: Architecture and Design
For any security checks that are performed on the client side, ensure that these checks are duplicated on the server side, in order to avoid CWE-602. Attackers can bypass the client-side checks by modifying values after the checks have been performed, or by changing the client to remove the client-side checks entirely. Then, these modified values would be submitted to the server.

If available, use structured mechanisms that automatically enforce the separation between data and code. These mechanisms may be able to provide the relevant quoting, encoding, and validation automatically, instead of relying on the developer to provide this capability at every point where output is generated.

Phase: Implementation
For every web page that is generated, use and specify a character encoding such as ISO-8859-1 or UTF-8. When an encoding is not specified, the web browser may choose a different encoding by guessing which encoding is actually being used by the web page. This can cause the web browser to treat certain sequences as special, opening up the client to subtle XSS attacks. See CWE-116 for more mitigations related to encoding/escaping.

To help mitigate XSS attacks against the user's session cookie, set the session cookie to be HttpOnly. In browsers that support the HttpOnly feature (such as more recent versions of Internet Explorer and Firefox), this attribute can prevent the user's session cookie from being accessible to malicious client-side scripts that use document.cookie. This is not a complete solution, since HttpOnly is not supported by all browsers. More importantly, XMLHTTPRequest and other powerful browser technologies provide read access to HTTP headers, including the Set-Cookie header in which the HttpOnly flag is set.

Assume all input is malicious. Use an "accept known good" input validation strategy, i.e., use an allow list of acceptable inputs that strictly conform to specifications. Reject any input that does not strictly conform to specifications, or transform it into something that does. Do not rely exclusively on looking for malicious or malformed inputs (i.e., do not rely on a deny list). However, deny lists can be useful for detecting potential attacks or determining which inputs are so malformed that they should be rejected outright.

When performing input validation, consider all potentially relevant properties, including length, type of input, the full range of acceptable values, missing or extra inputs, syntax, consistency across related fields, and conformance to business rules. As an example of business rule logic, "boat" may be syntactically valid because it only contains alphanumeric characters, but it is not valid if you are expecting colors such as "red" or "blue."

Ensure that you perform input validation at well-defined interfaces within the application. This will help protect the application even if a component is reused or moved elsewhere.
	

### Reference


* [ https://community.owasp.org/attacks/xss/ ](https://community.owasp.org/attacks/xss/)
* [ https://cwe.mitre.org/data/definitions/79.html ](https://cwe.mitre.org/data/definitions/79.html)


#### CWE Id: [ 79 ](https://cwe.mitre.org/data/definitions/79.html)


#### WASC Id: 8

#### Source ID: 1

### [ SQL Injection ](https://www.zaproxy.org/docs/alerts/40018/)



##### High (Low)

### Description

SQL injection may be possible.

* URL: https://nginx/projekti/pretraga%3Fq=%2527
  * Node Name: `https://nginx/projekti/pretraga (q)`
  * Method: `GET`
  * Parameter: `q`
  * Attack: `'`
  * Evidence: `HTTP/1.1 500 INTERNAL SERVER ERROR`
  * Other Info: ``


Instances: 1

### Solution

Do not trust client side input, even if there is client side validation in place.
In general, type check all data on the server side.
If the application uses JDBC, use PreparedStatement or CallableStatement, with parameters passed by '?'
If the application uses ASP, use ADO Command Objects with strong type checking and parameterized queries.
If database Stored Procedures can be used, use them.
Do *not* concatenate strings into queries in the stored procedure, or use 'exec', 'exec immediate', or equivalent functionality!
Do not create dynamic SQL queries using simple string concatenation.
Escape all data received from the client.
Apply an 'allow list' of allowed characters, or a 'deny list' of disallowed characters in user input.
Apply the principle of least privilege by using the least privileged database user possible.
In particular, avoid using the 'sa' or 'db-owner' database users. This does not eliminate SQL injection, but minimizes its impact.
Grant the minimum database access that is necessary for the application.

### Reference


* [ https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html ](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)


#### CWE Id: [ 89 ](https://cwe.mitre.org/data/definitions/89.html)


#### WASC Id: 19

#### Source ID: 1

### [ Absence of Anti-CSRF Tokens ](https://www.zaproxy.org/docs/alerts/10202/)



##### Medium (Low)

### Description

No Anti-CSRF tokens were found in a HTML submission form.
A cross-site request forgery is an attack that involves forcing a victim to send an HTTP request to a target destination without their knowledge or intent in order to perform an action as the victim. The underlying cause is application functionality using predictable URL/form actions in a repeatable way. The nature of the attack is that CSRF exploits the trust that a web site has for a user. By contrast, cross-site scripting (XSS) exploits the trust that a user has for a web site. Like XSS, CSRF attacks are not necessarily cross-site, but they can be. Cross-site request forgery is also known as CSRF, XSRF, one-click attack, session riding, confused deputy, and sea surf.

CSRF attacks are effective in a number of situations, including:
    * The victim has an active session on the target site.
    * The victim is authenticated via HTTP auth on the target site.
    * The victim is on the same local network as the target site.

CSRF has primarily been used to perform an action against a target site using the victim's privileges, but recent techniques have been discovered to disclose information by gaining access to the response. The risk of information disclosure is dramatically increased when the target site is vulnerable to XSS, because XSS can be used as a platform for CSRF, allowing the attack to operate within the bounds of the same-origin policy.

* URL: https://nginx/projekti/1
  * Node Name: `https://nginx/projekti/1`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<form class="inline" method="post" action="/odjava">`
  * Other Info: `No known Anti-CSRF token [anticsrf, CSRFToken, __RequestVerificationToken, csrfmiddlewaretoken, authenticity_token, OWASP_CSRFTOKEN, anoncsrf, csrf_token, _csrf, _csrfSecret, __csrf_magic, CSRF, _token, _csrf_token, _csrfToken] was found in the following HTML form: [Form 2: "" ].`
* URL: https://nginx/projekti/2
  * Node Name: `https://nginx/projekti/2`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<form class="inline" method="post" action="/odjava">`
  * Other Info: `No known Anti-CSRF token [anticsrf, CSRFToken, __RequestVerificationToken, csrfmiddlewaretoken, authenticity_token, OWASP_CSRFTOKEN, anoncsrf, csrf_token, _csrf, _csrfSecret, __csrf_magic, CSRF, _token, _csrf_token, _csrfToken] was found in the following HTML form: [Form 2: "" ].`
* URL: https://nginx/projekti/2
  * Node Name: `https://nginx/projekti/2`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<form class="inline" method="post" action="/projekti/2/obrisi">`
  * Other Info: `No known Anti-CSRF token [anticsrf, CSRFToken, __RequestVerificationToken, csrfmiddlewaretoken, authenticity_token, OWASP_CSRFTOKEN, anoncsrf, csrf_token, _csrf, _csrfSecret, __csrf_magic, CSRF, _token, _csrf_token, _csrfToken] was found in the following HTML form: [Form 3: "" ].`
* URL: https://nginx/projekti/3
  * Node Name: `https://nginx/projekti/3`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<form class="inline" method="post" action="/odjava">`
  * Other Info: `No known Anti-CSRF token [anticsrf, CSRFToken, __RequestVerificationToken, csrfmiddlewaretoken, authenticity_token, OWASP_CSRFTOKEN, anoncsrf, csrf_token, _csrf, _csrfSecret, __csrf_magic, CSRF, _token, _csrf_token, _csrfToken] was found in the following HTML form: [Form 2: "" ].`
* URL: https://nginx/robots.txt
  * Node Name: `https://nginx/robots.txt`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `<form class="inline" method="post" action="/odjava">`
  * Other Info: `No known Anti-CSRF token [anticsrf, CSRFToken, __RequestVerificationToken, csrfmiddlewaretoken, authenticity_token, OWASP_CSRFTOKEN, anoncsrf, csrf_token, _csrf, _csrfSecret, __csrf_magic, CSRF, _token, _csrf_token, _csrfToken] was found in the following HTML form: [Form 2: "" ].`

Instances: Systemic


### Solution

Phase: Architecture and Design
Use a vetted library or framework that does not allow this weakness to occur or provides constructs that make this weakness easier to avoid.
For example, use anti-CSRF packages such as the OWASP CSRFGuard.

Phase: Implementation
Ensure that your application is free of cross-site scripting issues, because most CSRF defenses can be bypassed using attacker-controlled script.

Phase: Architecture and Design
Generate a unique nonce for each form, place the nonce into the form, and verify the nonce upon receipt of the form. Be sure that the nonce is not predictable (CWE-330).
Note that this can be bypassed using XSS.

Identify especially dangerous operations. When the user performs a dangerous operation, send a separate confirmation request to ensure that the user intended to perform that operation.
Note that this can be bypassed using XSS.

Use the ESAPI Session Management control.
This control includes a component for CSRF.

Do not use the GET method for any request that triggers a state change.

Phase: Implementation
Check the HTTP Referer header to see if the request originated from an expected page. This could break legitimate functionality, because users or proxies may have disabled sending the Referer for privacy reasons.

### Reference


* [ https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html ](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
* [ https://cwe.mitre.org/data/definitions/352.html ](https://cwe.mitre.org/data/definitions/352.html)


#### CWE Id: [ 352 ](https://cwe.mitre.org/data/definitions/352.html)


#### WASC Id: 9

#### Source ID: 3

### [ Authentication Request Identified ](https://www.zaproxy.org/docs/alerts/10111/)



##### Informational (Low)

### Description

The given request has been identified as an authentication request. The 'Other Info' field contains a set of key=value lines which identify any relevant fields. If the request is in a context which has an Authentication Method set to "Auto-Detect" then this rule will change the authentication to match the request identified.

* URL: https://nginx/admin/korisnici/novi
  * Node Name: `https://nginx/admin/korisnici/novi ()(password,role,username)`
  * Method: `POST`
  * Parameter: `username`
  * Attack: ``
  * Evidence: `password`
  * Other Info: `userParam=username
userValue=ZAP
passwordParam=password
referer=https://nginx/admin/korisnici/novi`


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

* URL: https://nginx/projekti/1
  * Node Name: `https://nginx/projekti/1`
  * Method: `GET`
  * Parameter: `cache-control`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/projekti/2
  * Node Name: `https://nginx/projekti/2`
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
* URL: https://nginx/admin/korisnici/4/uredi
  * Node Name: `https://nginx/admin/korisnici/4/uredi`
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
* URL: https://nginx/projekti/4
  * Node Name: `https://nginx/projekti/4`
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
* URL: https://nginx/projekti/novi
  * Node Name: `https://nginx/projekti/novi`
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
  * Node Name: `https://nginx/admin/korisnici/1/uredi ()(is_active,password,role)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/2/uredi
  * Node Name: `https://nginx/admin/korisnici/2/uredi ()(is_active,password,role)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/3/uredi
  * Node Name: `https://nginx/admin/korisnici/3/uredi ()(is_active,password,role)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/4/uredi
  * Node Name: `https://nginx/admin/korisnici/4/uredi ()(is_active,password,role)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/admin/korisnici/novi
  * Node Name: `https://nginx/admin/korisnici/novi ()(password,role,username)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/1/dokumenti
  * Node Name: `https://nginx/projekti/1/dokumenti ()(file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/1/uredi
  * Node Name: `https://nginx/projekti/1/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/2/dokumenti
  * Node Name: `https://nginx/projekti/2/dokumenti ()(file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/2/uredi
  * Node Name: `https://nginx/projekti/2/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/3/dokumenti
  * Node Name: `https://nginx/projekti/3/dokumenti ()(file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/3/uredi
  * Node Name: `https://nginx/projekti/3/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/4/dokumenti
  * Node Name: `https://nginx/projekti/4/dokumenti ()(file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/4/uredi
  * Node Name: `https://nginx/projekti/4/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/5/dokumenti
  * Node Name: `https://nginx/projekti/5/dokumenti ()(file)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/5/uredi
  * Node Name: `https://nginx/projekti/5/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/novi
  * Node Name: `https://nginx/projekti/novi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/4/uredi
  * Node Name: `https://nginx/projekti/4/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`
* URL: https://nginx/projekti/novi
  * Node Name: `https://nginx/projekti/novi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `session`
  * Attack: ``
  * Evidence: `session`
  * Other Info: `cookie:session`


Instances: 32

### Solution

This is an informational alert rather than a vulnerability and so there is nothing to fix.

### Reference


* [ https://www.zaproxy.org/docs/desktop/addons/authentication-helper/session-mgmt-id/ ](https://www.zaproxy.org/docs/desktop/addons/authentication-helper/session-mgmt-id/)



#### Source ID: 3

### [ User Agent Fuzzer ](https://www.zaproxy.org/docs/alerts/10104/)



##### Informational (Medium)

### Description

Check for differences in response based on fuzzed User Agent (eg. mobile sites, access as a Search Engine Crawler). Compares the response statuscode and the hashcode of the response body with the original response.

* URL: https://nginx/projekti/1/uredi
  * Node Name: `https://nginx/projekti/1/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1)`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/projekti/1/uredi
  * Node Name: `https://nginx/projekti/1/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 6.0)`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/projekti/1/uredi
  * Node Name: `https://nginx/projekti/1/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 8.0; Windows NT 6.1)`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/projekti/1/uredi
  * Node Name: `https://nginx/projekti/1/uredi ()(client_id,description,manager_id,name)`
  * Method: `POST`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/5.0 (Windows NT 10.0; Trident/7.0; rv:11.0) like Gecko`
  * Evidence: ``
  * Other Info: ``
* URL: https://nginx/projekti/1/uredi
  * Node Name: `https://nginx/projekti/1/uredi ()(client_id,description,manager_id,name)`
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


