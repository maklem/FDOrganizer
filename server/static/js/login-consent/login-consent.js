import { store } from "./state.js"

import { setup } from "../setup.js";

const template = await setup('login-consent');

export default {
    components: {
    },
    data() {
        return {
            store,
        }
    },
    async mounted() {
        store.load()
    },
    i18n: {
        messages: store.messages
    },
    template
}