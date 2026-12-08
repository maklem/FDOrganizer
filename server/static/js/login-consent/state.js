import {reactive} from 'vue';
import {get} from "../http.js"


export const store = reactive({
    loading: false,
    messages: {en: "loading..."},
    load,
});

async function load() {
    if (store.loading) {
        return
    }
    store.loading = true
    const messages = await get(`/info/consent`)
    for (const [key, value] of Object.entries(messages)){
        store.messages[key] = {
            "login.consent": value
        }
    }
}
