from decimal import Decimal

from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.schemas.role import RoleCreate

DEFAULT_RESULT_LIMIT = 10

DEFAULT_ROLES: list[RoleCreate] = [
    RoleCreate(name=RoleType.ADMIN, description="System Administrator"),
    RoleCreate(name=RoleType.USER, description="Regular User"),
]

TOKEN_URL = "/api/v1/auth/login"

MAX_INT = 2_147_483_647
MAX_SESSION = 3
TEST_SESSIONS_REJECTED = 7
MAX_TEST_TTL = 900

CENT = Decimal("0.01")
ZERO = Decimal("0.00")

RATE_LIMIT = 100
WINDOW_SECONDS = 60

INCREMENT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

return count
"""


CREATE_SESSION_SCRIPT = """
local sessions_key = KEYS[1]
local session_key = KEYS[2]

local jti = ARGV[1]
local session_data = ARGV[2]
local ttl = tonumber(ARGV[3])
local max_sessions = tonumber(ARGV[4])

-- Valida os argumentos
if not ttl or ttl <= 0 or ttl ~= math.floor(ttl) then
    return redis.error_reply('Invalid session TTL')
end

if not max_sessions or max_sessions <= 0 then
    return redis.error_reply('Invalid maximum sessions')
end

if not jti or jti == '' or not session_data then
    return redis.error_reply('Invalid session data')
end

-- Impede reutilização de um JTI existente
if redis.call('EXISTS', session_key) == 1 then
    return redis.error_reply('Session JTI already exists')
end

-- Remove referências para sessões inexistentes
local sessions = redis.call('SMEMBERS', sessions_key)

for _, session_jti in ipairs(sessions) do
    if redis.call('EXISTS', 'session:' .. session_jti) == 0 then
        redis.call('SREM', sessions_key, session_jti)
    end
end

-- Verifica o limite
if redis.call('SCARD', sessions_key) >= max_sessions then
    return 0
end

-- Cria a sessão
redis.call('SET', session_key, session_data, 'EX', ttl)

-- Atualiza o índice
redis.call('SADD', sessions_key, jti)

return 1
"""


REVOKE_SESSION_SCRIPT = """
local sessions_key = KEYS[1]
local session_key = KEYS[2]

local jti = ARGV[1]
local user_id = tonumber(ARGV[2])

-- Consulta os dados da sessão
local session_data = redis.call('GET', session_key)

if not session_data then
    redis.call('SREM', sessions_key, jti)
    return 0
end

-- Decodifica os dados armazenados
local success, session = pcall(cjson.decode, session_data)

if not success or tonumber(session.user_id) ~= user_id
    or session.jti ~= jti then
    return 0
end

-- Revoga a sessão e atualiza o índice
redis.call('DEL', session_key)
redis.call('SREM', sessions_key, jti)

return 1
"""


REVOKE_ALL_SESSIONS_SCRIPT = """
local sessions_key = KEYS[1]
local user_id = tonumber(ARGV[1])

local sessions = redis.call('SMEMBERS', sessions_key)
local revoked_count = 0

for _, jti in ipairs(sessions) do
    local session_key = 'session:' .. jti
    local session_data = redis.call('GET', session_key)

    if not session_data then
        redis.call('SREM', sessions_key, jti)
    else
        local success, session = pcall(cjson.decode, session_data)

        if success
            and tonumber(session.user_id) == user_id
            and session.jti == jti then

            revoked_count = revoked_count
                + redis.call('DEL', session_key)

            redis.call('SREM', sessions_key, jti)
        end
    end
end

-- Remove o índice quando estiver vazio
if redis.call('SCARD', sessions_key) == 0 then
    redis.call('DEL', sessions_key)
end

return revoked_count
"""


LIST_SESSIONS_SCRIPT = """
local sessions_key = KEYS[1]
local user_id = tonumber(ARGV[1])

local sessions = redis.call('SMEMBERS', sessions_key)
local active_sessions = {}

for _, jti in ipairs(sessions) do
    local session_key = 'session:' .. jti
    local session_data = redis.call('GET', session_key)

    if not session_data then
        redis.call('SREM', sessions_key, jti)
    else
        local success, session = pcall(cjson.decode, session_data)

        if not success
            or tonumber(session.user_id) ~= user_id
            or session.jti ~= jti then

            redis.call('SREM', sessions_key, jti)
        else
            table.insert(active_sessions, session_data)
        end
    end
end

-- Remove o índice quando não houver sessões
if redis.call('SCARD', sessions_key) == 0 then
    redis.call('DEL', sessions_key)
end

return active_sessions
"""
