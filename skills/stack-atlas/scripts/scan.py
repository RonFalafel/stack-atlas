"""Leads in a repo: what it runs, serves, calls and stores, each with file:line. They say where to read, they are
not facts yet: a route may be dead and a variable unused. Values are never printed, only names and hosts."""
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

SKIP = re.compile(r"(^|/)(node_modules|vendor|\.github|third_party|dist|build|target|\.git|\.venv|venv|__pycache__|testdata|fixtures|__tests__|tests?|spec|e2e|docs?|examples?)(/|$)"
                  r"|(_test\.go|\.test\.[jt]sx?|\.spec\.[jt]sx?|_spec\.rb|\.min\.js|\.lock|-lock\.json|\.sum|\.snap|\.map|\.svg|\.md|\.pb\.go|_pb2.*\.py|_pb\.[jt]s)$", re.I)
CODE = {".go": "Go", ".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".jsx": "JavaScript",
        ".java": "Java", ".kt": "Kotlin", ".scala": "Scala", ".rb": "Ruby", ".php": "PHP", ".rs": "Rust", ".cs": "C#", ".ex": "Elixir",
        ".exs": "Elixir", ".swift": "Swift", ".dart": "Dart", ".cpp": "C++", ".cc": "C++", ".c": "C", ".hs": "Haskell", ".clj": "Clojure", ".lua": "Lua"}
CONF = {".yml", ".yaml", ".json", ".toml", ".env", ".properties", ".conf", ".tf", ".hcl", ".ini", ".xml", ".gradle", ".proto", ".graphql", ".example", ".tpl", ".sh"}

ROUTE = [
    re.compile(r"""@(?:app|router|bp|api|blueprint|\w*router|\w*_bp)\.(get|post|put|patch|delete|route|websocket)\(\s*["']([^"']*)"""),      # Flask, FastAPI
    re.compile(r"""@(Get|Post|Put|Patch|Delete|Controller|Path)\(\s*["']([^"']*)"""),                                                        # Nest, JAX-RS
    re.compile(r"""\b(?:app|router|server|route|routes|r|api|e|g|mux|group|fastify|instance|scope|\w*[rR]outer|\w*[gG]roup|\w*[mM]ux)\.(get|post|put|patch|delete|all|GET|POST|PUT|PATCH|DELETE|Get|Post|Put|Patch|Delete|HandleFunc|Handle|Any|Mount|map_get|MapGet|MapPost|MapPut|MapDelete)\(\s*["'`](/[^"'`]*)"""),
    re.compile(r"""\[(HttpGet|HttpPost|HttpPut|HttpDelete|HttpPatch|Route)\(\s*"([^"]*)"""),                                                 # ASP.NET
    re.compile(r"""\.Methods\(\s*"(\w+)"[^)]*\)\.Path(?:Prefix)?\(\s*"([^"]*)"""),                                                                       # gorilla/mux
    re.compile(r"""^\s*(get|post|put|patch|delete|resources|namespace|scope|socket|live)[\s(]+["':](/?[\w/:.*{}-]+)"""),                      # Rails, Sinatra, Phoenix
    re.compile(r"""\.(route)\(\s*"(/[^"]*)"\s*,\s*(?:get|post|put|patch|delete|web)"""),                                                     # axum, actix
    re.compile(r"""\b(re_path|path|url)\(\s*r?["']([^"']+)["']\s*,"""),                                                                      # Django
]
SPRING = re.compile(r"""@(Get|Post|Put|Patch|Delete|Request)Mapping\b([^"]*)(?:"([^"]*)")?(.*)""")
GRPC_IN = re.compile(r"\b(?:Register(\w+)Server|add_(\w+)Servicer_to_server|bindService|(\w+)Grpc\.(\w+)ImplBase|MapGrpcService<(\w+)>|(\w+)\.service\b)\s*\(")
GRPC_OUT = re.compile(r"\b(?:New(\w+)Client\(|(\w+)Stub\(|(\w+)Grpc\.new\w*Stub)")
TOPIC = re.compile(r"""(?i)(?:topics?|queue(?:_?name|_?url)?|exchange|subject|channel|stream)["']?\s*(?::=|=>|[:=(,])\s*\[?\s*["']([a-zA-Z][\w.:/{}$-]{2,80})["']""")
LISTEN = re.compile(r"""@(?:KafkaListener|RabbitListener|SqsListener|JmsListener|StreamListener)\([^)]*?["']([^"']+)""")
URL = re.compile(r"""https?://(?:[^/\s@"']*@)?(?![^/\s"']*@)([a-zA-Z0-9][\w.-]*\.[a-z]{2,}|[a-z][a-z0-9-]*(?::\d+|(?=["'/%$])))(/[\w./{}$:-]*)?""")
HOST = re.compile(r"""(?:[Hh]ost(?:name|Name)?|address)["']?\s*(?:[(:=]|=>)\s*["']?([a-z][a-z0-9]*(?:-[a-z0-9]+)*(?:\.[a-z][\w.-]*)?)["']?\s*(?:[),;}]|$)""")
ENV = re.compile(r"\b((?:[A-Z][A-Z0-9_]*_)?(?:URLS?|URI|HOST(?:NAME)?|ADDR|ADDRESS|ENDPOINT|SERVERS?|BROKERS?|TOPIC|QUEUE|BUCKET|TABLE|DATABASE|DSN|UPSTREAM|BACKEND)(?:_NAME)?)\b(?!_)")
# The value of a setting is shown only when its name says "host" and it has the form of one
HOSTLIKE = re.compile(r"(?:URLS?|URI|HOST(?:NAME)?|ADDR|ADDRESS|ENDPOINT|SERVERS?|BROKERS?|UPSTREAM|BACKEND)$")
SECRET = re.compile(r"PASS|PWD|SECRET|TOKEN|KEY|CRED|AUTH|SALT|PRIVATE")
PLAIN = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")          # a bare name, believed only for X_HOST and X_ADDR
SAFE = re.compile(r"^(?:[a-z][a-z+]*://)([a-z][\w-]*(?:\.[\w-]+)*(?::\d+)?)(?:/.*)?$|^([a-z][a-z0-9-]*(?:\.[a-z][a-z0-9-]*)*:\d+)$|^([a-z][a-z0-9-]*(?:\.[a-z][a-z0-9-]*)+)$")
STORES = {"postgres": "PostgreSQL|pgx|psycopg|postgresql|jackc/pgx|lib/pq|asyncpg|npgsql", "mysql": "mysql", "mongodb": "mongodb|mongoose|pymongo|mongo-driver",
          "redis": "redis|jedis|lettuce|valkey", "kafka": "kafka|sarama|confluent", "rabbitmq": "amqp|rabbit|pika|bunny", "nats": "nats", "elasticsearch": "elasticsearch|opensearch",
          "s3": "aws-sdk.*s3|service/s3|boto3|minio", "clickhouse": "clickhouse", "cassandra": "cassandra|gocql|scylla", "memcached": "memcache", "sqs": "service/sqs|client-sqs", "pubsub": "google.*pubsub",
          "dynamodb": "dynamodb", "celery": "celery", "sidekiq": "sidekiq", "temporal": "temporal", "stripe": "stripe", "twilio": "twilio", "sendgrid": "sendgrid", "openai": "openai",
          "anthropic": "anthropic", "sentry": "sentry", "opentelemetry": "opentelemetry", "prometheus": "prometheus|micrometer", "grpc": "grpc", "graphql": "graphql", "auth0": "auth0", "firebase": "firebase"}
STORE_URL = re.compile(r"""\b(postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|rediss|amqps?|nats|sqlserver|oracle|clickhouse|cassandra)://(?:[^/\s@"']*@)?(?![^/\s"']*@)([a-zA-Z0-9][\w.-]*)""")
BALANCED = re.compile(r"""\blb://([a-zA-Z0-9][\w.-]*)""")                    # Spring: a service by its name
GATEWAY = re.compile(r"""\bPath=(/[\w/{}*.,:-]*)""")                       # Spring Cloud Gateway
BROWSER = re.compile(r"""(?<![\w$])(?:fetch|axios(?:\.\w+)?|\$http(?:\.\w+)?|\$\.(?:get|post|ajax|getJSON)|ky(?:\.\w+)?)\(\s*(?:["']\w+["']\s*,\s*)?["'`](/?[a-zA-Z][\w/.{}$:-]*/[\w/.{}$:-]*|/[\w/.{}$:-]+)""")
API_PATH = re.compile(r"""["'`](/?api/[\w/.{}$:-]+)""")                 # in browser code, whatever function gets it
MANIFEST = {"package.json", "go.mod", "requirements.txt", "pyproject.toml", "Pipfile", "pom.xml", "build.gradle", "build.gradle.kts", "Gemfile", "composer.json", "Cargo.toml", "mix.exs", "build.sbt"}


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, encoding="utf-8", errors="replace")
    return r.stdout.strip() if r.returncode == 0 else ""


def path_of(host, path):
    """The path of an address, for hosts of your own, and only when it cannot hold a token."""
    if not path or "." in host or ":" in path or any(len(p) > 24 for p in path.split("/")):
        return ""
    return path[:50]


def files_of(repo):
    listed = git(repo, "ls-files", "-z").strip("\0")
    names = listed.split("\0") if listed else [p.relative_to(repo).as_posix() for p in repo.rglob("*") if p.is_file()]
    return [n for n in names if not SKIP.search(n)]


def for_tests(base, lines):
    """The lines of a list of libraries that only its tests or its developers need."""
    out, block, inside = set(), [], False
    for n, line in enumerate(lines, 1):
        if base == "pom.xml":                        # one <dependency> at a time
            block = [n] if "<dependency>" in line else block + [n]
            if "<scope>test" in line:
                inside = True
            if "</dependency>" in line:
                out |= set(block) if inside else set()
                block, inside = [], False
        elif base == "package.json":
            inside = inside or '"devDependencies"' in line
            if inside:
                out.add(n)
                inside = "}" not in line
        elif base in ("Pipfile", "Cargo.toml", "pyproject.toml"):
            if line.lstrip().startswith("["):
                inside = bool(re.search(r"dev", line))
            if inside:
                out.add(n)
        elif re.search(r":dev\b|:test\b|\btestImplementation\b|\btestRuntimeOnly\b", line):
            out.add(n)
    return out


def scan(repo):
    """{section: {what: [place, ...]}} and the languages by number of files."""
    found, langs = defaultdict(lambda: defaultdict(list)), Counter()
    for name in files_of(repo):
        path = repo / name
        ext, base = path.suffix.lower(), path.name
        compose = re.match(r"(docker-)?compose.*\.ya?ml$", base)
        wanted = ext in CODE or ext in CONF or base in MANIFEST or base.startswith(("Dockerfile", ".env", "Procfile", "Caddyfile", "nginx"))
        try:
            if not wanted or path.is_symlink() or path.stat().st_size > 600_000:
                continue
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        if ext in CODE:
            langs[CODE[ext]] += 1

        def add(section, what, n):
            place = "%s:%d" % (name, n)
            if place not in found[section][what]:
                found[section][what].append(place)
        if base.startswith("Dockerfile"):
            add("Builds an image", path.parent.relative_to(repo).as_posix() if path.parent != repo else repo.name, 1)
        if base in MANIFEST:
            tests = for_tests(base, lines)
            for n, line in enumerate(lines, 1):
                for store, pattern in STORES.items() if n not in tests else ():
                    if re.search(pattern, line, re.I):
                        add("Libraries for", store, n)
        if compose:
            block, service = "", ""
            step = next((len(l) - len(l.lstrip()) for l in lines if re.match(r"\s+[\w.-]+:\s*(&\S+)?\s*(#.*)?$", l)), 2)
            for n, line in enumerate(lines, 1):
                top = re.match(r"(\w[\w-]*):", line)
                block = top[1] if top else block
                one = re.match(r" {%d}([\w.-]+):\s*(&\S+)?\s*(#.*)?$" % step, line)
                if one and block == "services":
                    service = one[1]
                    add("Compose services", service, n)
                image = re.match(r"\s+image:\s*[\"']?([^\s\"'#]+)", line)
                if image and service and block == "services":
                    add("Images", "%s: %s" % (service, image[1]), n)
        if ext in (".yml", ".yaml", ".tpl") and not compose:
            kind = ""
            for n, line in enumerate(lines, 1):
                k = re.match(r"kind:\s*(\w+)", line)
                kind = k[1] if k else kind
                named = re.match(r"  name:\s*[\"']?([\w.{}$ -]+)", line)
                if named and kind in ("Deployment", "StatefulSet", "DaemonSet", "CronJob", "Job", "Ingress", "HTTPRoute", "VirtualService"):
                    add("Kubernetes", "%s %s" % (kind, "(name from a template)" if "{" in named[1] else named[1].strip()), n)
                    kind = ""
        if ext == ".proto":
            for n, line in enumerate(lines, 1):
                s = re.match(r"\s*service\s+(\w+)", line)
                if s:
                    add("Protobuf services", s[1], n)
        if re.search(r"(openapi|swagger)[^/]*\.(ya?ml|json)$", name, re.I):
            add("OpenAPI", name, 1)
        for n, line in enumerate(lines, 1):
            if len(line) > 600 or line.lstrip().startswith(("//", "#", "*", "/*", "<!--")):
                continue
            if ext in CODE:
                m = SPRING.search(line)
                if m:
                    verb = re.search(r"RequestMethod\.(\w+)", m[2] + m[4])
                    add("Serves", "%s %s" % (verb[1] if verb else "ANY" if m[1] == "Request" else m[1].upper(), m[3] or "(path of the class)"), n)
                for pattern in ROUTE:
                    m = pattern.search(line)
                    if m:
                        add("Serves", "%s %s" % (m[1].upper(), m[2] or "/"), n)
                        break
                m = GRPC_IN.search(line)
                if m:
                    add("Serves gRPC", next((g for g in m.groups() if g), "service"), n)
                m = GRPC_OUT.search(line)
                if m:
                    add("Calls gRPC", next(g for g in m.groups() if g), n)
                m = LISTEN.search(line)
                if m:
                    add("Topics and queues", m[1], n)
            for m in TOPIC.finditer(line):
                if ext != ".json" and not re.search(r"\s|^https?:", m[1]):
                    add("Topics and queues", m[1], n)
            for m in URL.finditer(line):
                host = m[1]
                if not re.search(r"(example\.(com|org)|w3\.org|localhost|127\.0|github\.com|githubusercontent|schemas?\.|npmjs|apache\.org|googleapis\.com/auth|json-schema|creativecommons|mozilla\.org|opensource\.org|gnu\.org|golang\.org|yarnpkg|pypi|maven)", host):
                    add("Addresses", host + path_of(host, m[2]), n)
            for m in STORE_URL.finditer(line):
                add("Addresses", "%s at %s" % (m[1], m[2]), n)
            for m in BALANCED.finditer(line):
                add("Addresses", m[1], n)
            if ext in CONF:
                for m in GATEWAY.finditer(line):
                    add("Gateway routes", m[1], n)
            if ext in (".js", ".mjs", ".jsx", ".ts", ".tsx"):
                serves = any(p.search(line) for p in ROUTE)
                for m in [*BROWSER.finditer(line), *(() if serves else API_PATH.finditer(line))]:
                    if all(len(p) <= 24 for p in m[1].split("/")):
                        add("Calls by path", m[1], n)
            m = HOST.search(line)
            if m and (ext not in CODE or m[0].rstrip("),; }")[-1] in "\"'") and m[1] not in ("localhost", "true", "false", "null", "none", "string", "host", "hostname", "address", "self", "this", "req", "request"):
                add("Addresses", m[1], n)
            for m in ENV.finditer(line):
                if "_" not in m[1] or m[1] in ("NET_BIND_SERVICE",):
                    continue
                rest = re.match(r"""["']?\s*[:=]\s*["']?([^\s"',#]*)""", line[m.end():])
                host = SAFE.match(rest[1]) if rest and HOSTLIKE.search(m[1]) and not SECRET.search(m[1]) and ext not in CODE else None
                plain = rest and re.search(r"(HOST(NAME)?|ADDR|ADDRESS)$", m[1]) and not SECRET.search(m[1]) and ext not in CODE and PLAIN.match(rest[1])
                add("Settings", m[1] + (" = " + (rest[1] if plain else next(h for h in host.groups() if h)) if host or plain else ""), n)
    return found, langs


ORDER = ["Compose services", "Images", "Kubernetes", "Builds an image", "Libraries for", "Serves", "Serves gRPC", "Protobuf services", "OpenAPI",
         "Gateway routes", "Calls gRPC", "Calls by path", "Addresses", "Topics and queues", "Settings"]


def main(repos, most=40):
    for repo in repos:
        repo = Path(repo).resolve()
        if not repo.is_dir():
            sys.exit("%s is not a folder" % repo)
        found, langs = scan(repo)
        sha = git(repo, "rev-parse", "--short=10", "HEAD")
        print("# %s%s" % (repo.name, "@" + sha if sha else " (not a git repo: a proof needs a commit)"))
        if git(repo, "config", "core.sparseCheckout") == "true":
            print("Careful: a sparse clone, only a part of its files is here: %s" % ", ".join(git(repo, "sparse-checkout", "list").split()[:8]))
        print("Languages: " + (", ".join("%s %d" % x for x in langs.most_common(5)) or "none"))
        for section in ORDER:
            some = found.get(section)
            if not some:
                continue
            print("\n## %s (%d)" % (section, len(some)))
            inside = (lambda w: "." in w.split("/")[0] and " at " not in w) if section == "Addresses" else (lambda w: False)     # own hosts before the internet
            for what, places in sorted(some.items(), key=lambda x: (inside(x[0]), -len(x[1]), x[0]))[:most]:
                print("- %s  [%s%s]" % (what, ", ".join(places[:2]), ", +%d" % (len(places) - 2) if len(places) > 2 else ""))
            if len(some) > most:
                print("- … and %d more, see them with --all" % (len(some) - most))
        print()
