"""Inject PostHog analytics (cookieless) into every HTML page of the built site.

Usage: python3 tools/analytics.py _site
Runs at build time so sealed day pages never need re-sealing.
Tracks page views, clicks (autocapture) and an `egg_found` event when a day's egg badge appears.
"""
import os
import sys

KEY = os.environ.get("POSTHOG_KEY", "phc_q5KhGBtk3TbmmATcSMtz3jnnmd8FSxsTaaxmb2Heeo4P")
HOST = os.environ.get("POSTHOG_HOST", "https://us.i.posthog.com")
MARK = "<!-- posthog -->"

HEAD = MARK + """<script>
!function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(p=t.createElement("script")).type="text/javascript",p.crossOrigin="anonymous",p.async=!0,p.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r);var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],u.toString=function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e},u.people.toString=function(){return u.toString(1)+".people (stub)"},o="init capture register register_once register_for_session unregister unregister_for_session getFeatureFlag getFeatureFlagPayload isFeatureEnabled reloadFeatureFlags updateEarlyAccessFeatureEnrollment getEarlyAccessFeatures on onFeatureFlags onSessionId getSurveys getActiveMatchingSurveys renderSurvey canRenderSurvey getNextSurveyStep identify setPersonProperties group resetGroups setPersonPropertiesForFlags resetPersonPropertiesForFlags setGroupPropertiesForFlags resetGroupPropertiesForFlags reset get_distinct_id getGroups get_session_id get_session_replay_url alias set_config startSessionRecording stopSessionRecording sessionRecordingStarted captureException loadToolbar get_property getSessionProperty createPersonProfile opt_in_capturing opt_out_capturing has_opted_in_capturing has_opted_out_capturing clear_opt_in_out_capturing debug".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);
posthog.init("%s",{api_host:"%s",defaults:"2026-08-30",cookieless_mode:"always",person_profiles:"identified_only"});
</script>""" % (KEY, HOST)

BODY = """<script>
(function(){var b=document.getElementById("dd-badge");if(!b||!window.posthog)return;
var m=location.pathname.match(/^\\/(\\d+)\\//),day=m?+m[1]:null,sent=false;
new MutationObserver(function(){if(!sent&&b.classList.contains("show")){sent=true;posthog.capture("egg_found",{day:day})}}).observe(b,{attributes:true,attributeFilter:["class"]});})();
</script>"""


def inject(path):
    html = open(path, encoding="utf-8").read()
    if MARK in html:
        return False
    low = html.lower()
    i = low.find("</head>")
    html = html[:i] + HEAD + html[i:] if i >= 0 else HEAD + html
    low = html.lower()
    j = low.rfind("</body>")
    html = html[:j] + BODY + html[j:] if j >= 0 else html + BODY
    open(path, "w", encoding="utf-8").write(html)
    return True


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "_site"
    n = 0
    for d, _, files in os.walk(root):
        for f in files:
            if f.endswith(".html") and inject(os.path.join(d, f)):
                n += 1
    print("analytics: tagged %d pages" % n)
