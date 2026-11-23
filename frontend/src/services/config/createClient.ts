import axios, {
    type AxiosInstance
} from "axios";

interface ClientOptions {
    baseURL: string;
    timeout: number;
    withCredentials: boolean;
}

export function createClient(
    options: ClientOptions
): AxiosInstance {
    return axios.create({
        baseURL: options.baseURL,
        timeout: options.timeout,
        withCredentials: options.withCredentials,

        headers: {
            Accept: "application/json",
            "Content-Type": "application/json"
        }
    });
}