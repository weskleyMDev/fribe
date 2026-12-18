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

local session_id = ARGV[1]
local session_data = ARGV[2]
local ttl = tonumber(ARGV[3])
local max_sessions = tonumber(ARGV[4])

if not ttl or ttl <= 0 or ttl ~= math.floor(ttl) then
    return redis.error_reply('Invalid session TTL')
end

if not max_sessions or max_sessions <= 0 then
    return redis.error_reply('Invalid maximum sessions')
end

if not session_id or session_id == '' or not session_data then
    return redis.error_reply('Invalid session data')
end

if redis.call('EXISTS', session_key) == 1 then
    return redis.error_reply('Session ID already exists')
end

local sessions = redis.call('SMEMBERS', sessions_key)

for _, id in ipairs(sessions) do
    if redis.call('EXISTS', 'session:' .. id) == 0 then
        redis.call('SREM', sessions_key, id)
    end
end

if redis.call('SCARD', sessions_key) >= max_sessions then
    return 0
end

redis.call('SET', session_key, session_data, 'EX', ttl)
redis.call('SADD', sessions_key, session_id)

return 1
"""


REVOKE_SESSION_SCRIPT = """
local sessions_key = KEYS[1]
local session_key = KEYS[2]

local session_id = ARGV[1]
local user_id = tonumber(ARGV[2])

local session_data = redis.call('GET', session_key)

if not session_data then
    redis.call('SREM', sessions_key, session_id)
    return 0
end

local success, session = pcall(cjson.decode, session_data)

if not success
    or tonumber(session.user_id) ~= user_id
    or session.session_id ~= session_id then
    return 0
end

redis.call('DEL', session_key)
redis.call('SREM', sessions_key, session_id)

return 1
"""


REVOKE_ALL_SESSIONS_SCRIPT = """
local sessions_key = KEYS[1]
local user_id = tonumber(ARGV[1])

local sessions = redis.call('SMEMBERS', sessions_key)
local revoked_count = 0

for _, session_id in ipairs(sessions) do
    local session_key = 'session:' .. session_id
    local session_data = redis.call('GET', session_key)

    if not session_data then
        redis.call('SREM', sessions_key, session_id)
    else
        local success, session = pcall(cjson.decode, session_data)

        if success
            and tonumber(session.user_id) == user_id
            and session.session_id == session_id then

            revoked_count = revoked_count
                + redis.call('DEL', session_key)

            redis.call('SREM', sessions_key, session_id)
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

for _, session_id in ipairs(sessions) do
    local session_key = 'session:' .. session_id
    local session_data = redis.call('GET', session_key)

    if not session_data then
        redis.call('SREM', sessions_key, session_id)
    else
        local success, session = pcall(cjson.decode, session_data)

        if not success
            or tonumber(session.user_id) ~= user_id
            or session.session_id ~= session_id then

            redis.call('SREM', sessions_key, session_id)
        else
            table.insert(active_sessions, session_data)
        end
    end
end

if redis.call('SCARD', sessions_key) == 0 then
    redis.call('DEL', sessions_key)
end

return active_sessions
"""
