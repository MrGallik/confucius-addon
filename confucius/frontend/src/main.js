import './assets/main.css'

import { createApp } from 'vue'
import App from './App.vue'

createApp(App).mount('#app')

// Remove the inline loader once Vue has taken over
const loader = document.getElementById('initial-loader')
if (loader) loader.remove()
