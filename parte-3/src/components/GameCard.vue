<script setup lang="ts">
import type { Game } from '@/types/game';

defineProps<{
  game: Game
}>();

const emit = defineEmits<{
  play: [game: Game]
}>();

</script>

<template>
    <div class="game-card">
        <div class="game-image-container">
            <img 
                :src="game.img_url"
                :alt="game.title" 
                class="game-img"
                loading="lazy"
            />
        </div>
        <div class="game-info">
            <h3 class="game-title">{{ game.title }}</h3>
            <div class="game-category-container">
                <span 
                    v-for="category in game.categories"
                    class="game-category-badge"
                >
                    {{category }}
                </span>
            </div>
            <p class="game-year">{{ game.year }}</p>
            <p class="game-description">{{ game.description }}</p>
            <button class="game-play-btn" @click="emit('play', game)">Jugar</button>
        </div>
    </div>

</template>

<style scoped src="../assets/css/gameCard.css">
</style>