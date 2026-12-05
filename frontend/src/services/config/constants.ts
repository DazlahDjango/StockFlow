export const HTTP_HEADERS = {
    authorization: "Authorization",
    contentType: "Content-Type",
    accept: "Accept",
    requestId: "X-Request-Id",
    requestTimestamp: "X-Request-Timestamp",
} as const;

export const AUTH_SCHEMES = {
    bearer: "Bearer",
    apiKey: "ApiKey",
} as const;

export const CONTENT_TYPES = {
    json: "application/json",
    multipart: "multipart/form-data",
    formUrlEncoded: "application/x-www-form-urlencoded",
} as const;

export const HTTP_STATUS = {
    ok: 200,
    created: 201,
    noContent: 204,
    badRequest: 400,
    unauthorized: 401,
    forbidden: 403,
    notFound: 404,
    conflict: 409,
    unprocessable: 422,
    tooManyRequests: 429,
    internalError: 500,
    serviceUnavailable: 503,
    gatewayTimeout: 504,
} as const;

export const PUBLIC_PATH_PREFIXES = [
    "/auth/login/",
    "/auth/mfa/verify/",
    "/auth/register/",
    "/auth/email/verify/confirm/",
    "/auth/email/verify/resend/",
    "/auth/password/reset/",
    "/auth/password/reset/confirm/",
] as const;

export const AUTH_PATH_SUFFIXES = {
    login: "/auth/login/",
    logout: "/auth/logout/",
    refresh: "/auth/refresh/",
    mfaVerify: "/auth/mfa/verify/",
} as const;

export const RETRYABLE_STATUS = new Set<number>([
    408,
    425,
    429,
    500,
    502,
    503,
    504,
]);

export const RETRYABLE_METHODS = new Set<string>([
    "GET",
    "HEAD",
    "OPTIONS",
]);

export const NON_RETRYABLE_ERROR_CODES = new Set<string>([
    "ERR_CANCELED",
    "ECONNABORTED",
]);