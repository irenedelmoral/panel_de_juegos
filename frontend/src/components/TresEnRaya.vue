<script setup lang="ts">

import {ref, computed} from "vue";

const emit = defineEmits<{
    (e: "close"): void;
}>();

const board = ref<(string | null)[]>(Array(9).fill(null));
const currentPlayer = ref("X");
const winningCombinations: [number, number, number][] = [
    [0, 1, 2],
    [3, 4, 5],
    [6, 7, 8],
    [0, 3, 6],
    [1, 4, 7],
    [2, 5, 8],
    [0, 4, 8],
    [2, 4, 6],
];

const winner = computed(() => {
    for (const [a, b, c] of winningCombinations){
        if (
            board.value[a] &&
            board.value[a] === board.value[b] &&
            board.value[a] === board.value[c]
        ) {
            return board.value[a];
        }
    }
});

const isDraw = computed(() => {
    return !winner.value && board.value.every(cell => cell !== null);
});

function play(index: number){
    if (board.value[index] != null || winner.value || isDraw.value){
        return;
    }

    board.value[index] = currentPlayer.value;

    if (!winner.value) {
        if (currentPlayer.value === "X"){
            currentPlayer.value = "O";
        } else {
            currentPlayer.value = "X";
        }
    }
}

function resetGame() {
    board.value = Array(9).fill(null);
    currentPlayer.value = "X";
}

</script>

<template>
    <section class="tic-tac-toe-container">
        <header class="tic-tac-toe-header">
            <h1 class="tic-tac-toe-title">Tres en Raya</h1>

            <button 
                class="tic-tac-toe-close"
                @click="emit('close')"
            >
                x
            </button>
        </header>

        <div class="tic-tac-toe-info">
            <p 
                v-if="winner"
                :class="winner.toLocaleLowerCase() + '-winner'"
                class="tic-tac-toe-status winner"
            >
                ¡Ha ganado {{ winner }}! 🎉
            </p>

            <p 
                v-else-if="isDraw"
                class="tic-tac-toe-status draw"
            >
                Hay empate
            </p>

            <p 
                v-else
                :class="currentPlayer.toLowerCase() + '-turn'"
                class="tic-tac-toe-status"
            >
                Turno de {{ currentPlayer}}
            </p>
        </div>

        <div class="tic-tac-toe-board">
            <button
                v-for="(cell, index) in board"
                :key="index"
                class="tic-tac-toe-cell"
                :class="{
                    'tic-tac-toe-x': cell === 'X',
                    'tic-tac-toe-o': cell === 'O'
                }"
                @click="play(index)"
                :disabled="cell != null || !!winner || isDraw"
            >
                {{ cell }}
            </button>
        </div>
        <div class="tic-tac-toe-controls">
            <button
                class="tic-tac-toe-reset"
                @click="resetGame"
            >
                Nueva partida
            </button>
        </div>
    </section>
</template>

<style scoped src="../assets/css/tictactoe.css">
</style>