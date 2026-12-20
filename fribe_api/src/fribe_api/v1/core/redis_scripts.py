INCREMENT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

local ttl = redis.call('TTL', KEYS[1])

return {count, ttl}
"""


CREATE_SESSION_SCRIPT = """
local sessions_key = KEYS[1]
local session_key = KEYS[2]

local session_id_hash = ARGV[1]
local session_data = ARGV[2]
local ttl = tonumber(ARGV[3])
local max_sessions = tonumber(ARGV[4])

if not ttl or ttl <= 0 or ttl ~= math.floor(ttl) then
    return redis.error_reply('Invalid session TTL')
end

if not max_sessions
    or max_sessions <= 0
    or max_sessions ~= math.floor(max_sessions) then
    return redis.error_reply('Invalid maximum sessions')
end

if not session_id_hash or session_id_hash == ''
    or not session_data then
    return redis.error_reply('Invalid session data')
end

if redis.call('EXISTS', session_key) == 1 then
    return redis.error_reply('Session ID already exists')
end

local sessions = redis.call('SMEMBERS', sessions_key)

for _, session_hash in ipairs(sessions) do
    if redis.call('EXISTS', 'session:' .. session_hash) == 0 then
        redis.call('SREM', sessions_key, session_hash)
    end
end

if redis.call('SCARD', sessions_key) >= max_sessions then
    return 0
end

redis.call('SET', session_key, session_data, 'EX', ttl)
redis.call('SADD', sessions_key, session_id_hash)

return 1
"""


REVOKE_SESSION_SCRIPT = """
local sessions_key = KEYS[1]

local session_ref = ARGV[1]
local user_id = tonumber(ARGV[2])

local sessions = redis.call('SMEMBERS', sessions_key)

for _, session_hash in ipairs(sessions) do
    local session_key = 'session:' .. session_hash
    local session_data = redis.call('GET', session_key)

    if not session_data then
        redis.call('SREM', sessions_key, session_hash)
    else
        local success, session = pcall(cjson.decode, session_data)

        if not success
            or type(session) ~= 'table'
            or tonumber(session.user_id) ~= user_id
            or session.session_id_hash ~= session_hash then

            redis.call('SREM', sessions_key, session_hash)

        elseif session.session_ref == session_ref then

            redis.call('DEL', session_key)
            redis.call('SREM', sessions_key, session_hash)

            return 1
        end
    end
end

return 0
"""


REVOKE_ALL_SESSIONS_SCRIPT = """
local sessions_key = KEYS[1]
local user_id = tonumber(ARGV[1])

local sessions = redis.call('SMEMBERS', sessions_key)
local revoked_count = 0

for _, session_hash in ipairs(sessions) do
    local session_key = 'session:' .. session_hash
    local session_data = redis.call('GET', session_key)

    if not session_data then
        redis.call('SREM', sessions_key, session_hash)
    else
        local success, session = pcall(cjson.decode, session_data)

        if not success
            or type(session) ~= 'table'
            or tonumber(session.user_id) ~= user_id
            or session.session_id_hash ~= session_hash then

            redis.call('SREM', sessions_key, session_hash)

        else
            revoked_count = revoked_count
                + redis.call('DEL', session_key)

            redis.call('SREM', sessions_key, session_hash)
        end
    end
end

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

for _, session_hash in ipairs(sessions) do
    local session_key = 'session:' .. session_hash
    local session_data = redis.call('GET', session_key)

    if not session_data then
        redis.call('SREM', sessions_key, session_hash)
    else
        local success, session = pcall(cjson.decode, session_data)

        if not success
            or type(session) ~= 'table'
            or tonumber(session.user_id) ~= user_id
            or session.session_id_hash ~= session_hash
            or type(session.session_ref) ~= 'string'
            or type(session.created_at) ~= 'string'
            or type(session.expires_at) ~= 'string' then

            redis.call('SREM', sessions_key, session_hash)

        else
            local public_data = {
                session_ref = session.session_ref,
                created_at = session.created_at,
                expires_at = session.expires_at
            }

            table.insert(
                active_sessions,
                cjson.encode(public_data)
            )
        end
    end
end

if redis.call('SCARD', sessions_key) == 0 then
    redis.call('DEL', sessions_key)
end

return active_sessions
"""
