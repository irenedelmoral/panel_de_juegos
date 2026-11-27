<script setup lang="ts">

import {
    ref,
    computed,
    defineAsyncComponent,
    onMounted,
} from "vue";

import type { Game, GameForm } from "./types/game";
import axios from "axios";
import GameCard from "./components/GameCard.vue";

const api = axios.create({
    baseURL: "https://threshold-polyphonic-weather-zero.trycloudflare.com",
    timeout: 10000,
});

const games = ref<Game[]>([]);
const availableCategories = ref<string[]>([]);

const searchQuery = ref("");
const selectedCategories = ref(new Set(["Todos"]));
const selectedOrder = ref("descendente");
const order = ["ascendente", "descendente"];

const loading = ref(false);
const errorMessage = ref("");
const successMessage = ref("");

// Authentication
const token = ref<string | null>(null);
const username = ref("");
const password = ref("");
const showLogin = ref(false);

// Game form
const showGameForm = ref(false);
const editingGameId = ref<number | null>(null);

const emptyForm = (): GameForm => ({
    title: "",
    description: "",
    year: new Date().getFullYear(),
    url: "",
    img_url: "",
    categories: [],
});

const gameForm = ref<GameForm>(emptyForm());

// Tic-tac-toe
const showTresEnRaya = ref(false);
const activeGame = ref<any>(null);

const TicTacToe = defineAsyncComponent(() =>
    import("./components/TresEnRaya.vue")
);

const isAuthenticated = computed(() => token.value !== null);

const categories = computed(() =>
    ["Todos", ...availableCategories.value]
        .filter((value, index, array) => array.indexOf(value) === index)
        .sort((a, b) => {
            if (a === "Todos") return -1;
            if (b === "Todos") return 1;
            return a.localeCompare(b);
        })
);

const filteredGames = computed(() => {
    const query = searchQuery.value.toLowerCase();

    const filtered = games.value.filter((game) => {
        const matchesSearch =
            game.title.toLowerCase().includes(query);

        const selected = [...selectedCategories.value]
            .filter(category => category !== "Todos");

        const matchesCategories =
            selectedCategories.value.has("Todos") ||
            selected.every(category =>
                game.categories.includes(category)
            );

        return matchesSearch && matchesCategories;
    });

    return filtered.sort((a, b) => {
        const difference = a.year - b.year;
        return selectedOrder.value === "ascendente"
            ? difference
            : -difference;
    });
});

const stopWords = new Set([
    "a", "ante", "bajo", "cabe", "con", "contra", "de",
    "desde", "en", "entre", "hacia", "hasta", "para", "por",
    "según", "sin", "sobre", "tras", "versus", "mediante",
    "durante", "es", "un", "una", "tu", "y", "el", "la",
    "los", "las", "su", "o",
]);

const keywords = computed(() => {
    const list = filteredGames.value;

    if (list.length < 2) return [];

    const wordSets = list.map(game =>
        new Set(
            (
                game.description.toLowerCase()
                    .match(/\b[\p{L}\p{N}]+\b/gu) || []
            ).filter(word => !stopWords.has(word))
        )
    );
    
    //@ts-ignore
    return [...wordSets[0]]
        .filter(word => wordSets.every(set => set.has(word)))
        .sort();
});

function authHeaders() {
    if (!token.value) {
        throw new Error("Debes iniciar sesión para realizar esta acción.");
    }

    return {
        Authorization: token.value,
    };
}

function clearMessages() {
    errorMessage.value = "";
    successMessage.value = "";
}

function getErrorMessage(error: unknown): string {
    if (axios.isAxiosError(error)) {
        return error.response?.data?.error
            ?? error.message
            ?? "Error de comunicación con la API.";
    }

    return error instanceof Error
        ? error.message
        : "Ha ocurrido un error inesperado.";
}

// Load data from the API
async function loadGames() {
    const response = await api.get<Game[]>("/games");
    games.value = response.data;
}

async function loadCategories() {
    const response = await api.get("/categories");

    // Supports either ["RPG", ...] or [{ value: "RPG" }, ...].
    availableCategories.value = response.data.map(
        (category: string | { value: string }) =>
            typeof category === "string"
                ? category
                : category.value
    );
}

async function loadData() {
    loading.value = true;
    clearMessages();

    try {
        await Promise.all([
            loadGames(),
            loadCategories(),
        ]);
    } catch (error) {
        errorMessage.value =
            `No se pudieron cargar los datos: ${getErrorMessage(error)}`;
    } finally {
        loading.value = false;
    }
}

onMounted(loadData);

// Authentication
async function login() {
    clearMessages();

    try {
        const response = await api.post("/login", {
            username: username.value,
            password: password.value,
        });

        token.value = response.data.token;
        username.value = "";
        password.value = "";
        showLogin.value = false;

        successMessage.value = "Sesión iniciada correctamente.";
    } catch (error) {
        errorMessage.value =
            `No se pudo iniciar sesión: ${getErrorMessage(error)}`;
    }
}

function logout() {
    token.value = null;
    showGameForm.value = false;
    editingGameId.value = null;
    successMessage.value = "Sesión cerrada.";
}

// Category selection
function selectCategory(category: string) {
    if (category === "Todos") {
        selectedCategories.value = new Set(["Todos"]);
        return;
    }

    const selected = new Set(selectedCategories.value);
    selected.delete("Todos");

    if (selected.has(category)) {
        selected.delete(category);
    } else {
        selected.add(category);
    }

    if (selected.size === 0) {
        selected.add("Todos");
    }

    selectedCategories.value = selected;
}

// Create / edit game
function openCreateForm() {
    clearMessages();
    editingGameId.value = null;
    gameForm.value = emptyForm();
    showGameForm.value = true;
}

function openEditForm(game: Game) {
    clearMessages();
    editingGameId.value = game.id;

    gameForm.value = {
        title: game.title,
        description: game.description,
        year: game.year,
        url: game.url ?? "",
        img_url: game.img_url,
        categories: [...game.categories],
    };

    showGameForm.value = true;
}

async function saveGame() {
    clearMessages();

    try {
        const payload = {
            ...gameForm.value,
            url: gameForm.value.url.trim() || null,
        };

        if (editingGameId.value === null) {
            await api.post("/games", payload, {
                headers: authHeaders(),
            });

            successMessage.value = "Juego creado correctamente.";
        } else {
            await api.put(
                `/games/${editingGameId.value}`,
                payload,
                { headers: authHeaders() }
            );

            successMessage.value = "Juego actualizado correctamente.";
        }

        showGameForm.value = false;
        await loadData();
    } catch (error) {
        errorMessage.value =
            `No se pudo guardar el juego: ${getErrorMessage(error)}`;
    }
}

async function deleteGame(game: Game) {
    if (!window.confirm(`¿Seguro que quieres eliminar "${game.title}"?`)) {
        return;
    }

    clearMessages();

    try {
        await api.delete(`/games/${game.id}`, {
            headers: authHeaders(),
        });

        games.value = games.value.filter(
            item => item.id !== game.id
        );

        successMessage.value = "Juego eliminado correctamente.";
        await loadCategories();
    } catch (error) {
        errorMessage.value =
            `No se pudo eliminar el juego: ${getErrorMessage(error)}`;
    }
}

// Play games
function handlePlayGame(game: Game) {
    if (game.title === "Tres en raya") {
        activeGame.value = TicTacToe;
        showTresEnRaya.value = true;
    } else if (game.url) {
        window.open(game.url, "_blank", "noopener,noreferrer");
    }
}

function closeGame() {
    activeGame.value = null;
    showTresEnRaya.value = false;
}
</script>

<template>
    <div>
        <div v-if="showTresEnRaya" class="game-overlay">
            <div class="game-window">
                <component :is="activeGame" @close="closeGame" />
            </div>
        </div>

        <header class="page-header">
            <div class="header-main">
                <h1 class="page-title">🎮 Panel de Juegos</h1>

                <div class="search-bar">
                    <input
                        v-model="searchQuery"
                        type="text"
                        placeholder="Buscar juego..."
                    />
                </div>

                <div class="auth-controls">
                    <template v-if="isAuthenticated">
                        <span>Sesión iniciada: {{ username || "admin" }}</span>
                        <button @click="openCreateForm">
                            Añadir juego
                        </button>
                        <button @click="logout">
                            Cerrar sesión
                        </button>
                    </template>

                    <button class="login-btn" v-else @click="showLogin = !showLogin">
                        Iniciar sesión
                    </button>
                </div>
            </div>

            <form
                v-if="showLogin && !isAuthenticated"
                class="auth-form"
                @submit.prevent="login"
            >
                <h2>Iniciar sesión</h2>

                <button class="login-close" type="button" @click="showLogin = false">
                    X
                </button>

                <input
                    v-model="username"
                    placeholder="Usuario"
                    autocomplete="username"
                    required
                />

                <input
                    v-model="password"
                    type="password"
                    placeholder="Contraseña"
                    autocomplete="current-password"
                    required
                />

                <button type="submit">Entrar</button>
            </form>

            <nav class="header-categories filter">
                <button
                    v-for="category in categories"
                    :key="category"
                    :class="{ active: selectedCategories.has(category) }"
                    @click="selectCategory(category)"
                >
                    {{ category }}
                </button>
            </nav>

            <nav class="header-order order">
                <button
                    v-for="item in order"
                    :key="item"
                    :class="{ active: selectedOrder === item }"
                    @click="selectedOrder = item"
                >
                    {{ item }}
                </button>
            </nav>
        </header>

        <main class="dashboard-container">
            <p v-if="loading">Cargando juegos...</p>

            <p v-if="errorMessage" class="error-message">
                {{ errorMessage }}
            </p>

            <p v-if="successMessage" class="success-message">
                {{ successMessage }}
            </p>

            <form
                v-if="showGameForm && isAuthenticated"
                class="game-form"
                @submit.prevent="saveGame"
            >
                <button
                    type="button"
                    class="game-form-close"
                    aria-label="Cerrar formulario"
                    @click="showGameForm = false"
                >
                    &times;
                </button>
                <h2>
                    {{ editingGameId === null ? "Crear juego" : "Editar juego" }}
                </h2>

                <label>
                    Título
                    <input v-model="gameForm.title" required maxlength="100" />
                </label>

                <label>
                    Descripción
                    <textarea v-model="gameForm.description" required />
                </label>

                <label>
                    Año
                    <input
                        v-model.number="gameForm.year"
                        type="number"
                        min="1"
                        max="32767"
                        required
                    />
                </label>

                <label>
                    URL del juego (opcional)
                    <input v-model="gameForm.url" type="url" />
                </label>

                <label>
                    URL de la imagen
                    <input v-model="gameForm.img_url" type="url" required />
                </label>

                <fieldset>
                    <legend>Categorías</legend>

                    <label
                        v-for="category in availableCategories"
                        :key="category"
                    >
                        <input
                            v-model="gameForm.categories"
                            type="checkbox"
                            :value="category"
                        />
                        {{ category }}
                    </label>

                    <p>
                        Si necesitas una categoría nueva, tendrás que crearla
                        en la base de datos. De momento no hay endpoint en la
                        API para crear nuevas categorias.
                    </p>
                </fieldset>

                <button type="submit">
                    {{ editingGameId === null ? "Crear" : "Guardar cambios" }}
                </button>
            </form>

            <section class="games-container">
                <div
                    v-for="game in filteredGames"
                    :key="game.id"
                    class="game-item"
                >
                    <GameCard
                        :game="game"
                        @play="handlePlayGame"
                    />

                    <div v-if="isAuthenticated" class="game-admin-actions">
                        <button @click="openEditForm(game)">
                            Editar
                        </button>

                        <button @click="deleteGame(game)">
                            Eliminar
                        </button>
                    </div>
                </div>

                <div
                    v-if="!loading && filteredGames.length === 0"
                    class="no-results"
                >
                    No se encontraron juegos que coincidan con tu búsqueda.
                </div>
            </section>
        </main>

        <footer class="page-footer">
            <p v-for="keyword in keywords" :key="keyword">
                {{ keyword }}
            </p>
        </footer>
    </div>
</template>

<style src="./assets/css/main.css"></style>

<style scoped>
.error-message {
    color: #c62828;
}

.success-message {
    color: #2e7d32;
}
</style>
