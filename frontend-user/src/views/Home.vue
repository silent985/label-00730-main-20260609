<template>
  <div class="min-h-screen">
    <!-- Hero区域 -->
    <section class="relative py-20 px-4 overflow-hidden">
      <!-- 背景装饰 -->
      <div class="absolute inset-0 overflow-hidden">
        <div
          class="absolute top-1/4 left-1/4 w-96 h-96 bg-cyan-500/20 rounded-full blur-3xl"
        ></div>
        <div
          class="absolute bottom-1/4 right-1/4 w-96 h-96 bg-blue-600/20 rounded-full blur-3xl"
        ></div>
      </div>

      <div class="max-w-7xl mx-auto relative z-10">
        <div class="text-center">
          <h1 class="text-4xl md:text-6xl font-bold mb-6">
            <span
              class="bg-gradient-to-r from-cyan-400 via-blue-500 to-cyan-400 bg-clip-text text-transparent"
            >
              正版游戏
            </span>
            <br />
            <span class="text-white">尽在游戏商城</span>
          </h1>
          <p class="text-xl text-slate-400 mb-8 max-w-2xl mx-auto">
            探索海量正版游戏，享受极致游戏体验。安全支付，即买即玩。
          </p>
          <div class="flex justify-center gap-4">
            <router-link to="/games" class="btn-cyber">
              浏览游戏库
            </router-link>
            <router-link
              to="/register"
              class="btn-cyber-outline"
              v-if="!userStore.isLoggedIn"
            >
              立即注册
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <!-- 推荐游戏 -->
    <section class="py-16 px-4">
      <div class="max-w-7xl mx-auto">
        <div class="flex items-center justify-between mb-8">
          <h2 class="text-2xl font-bold text-white flex items-center">
            <span class="w-1 h-6 bg-cyan-500 mr-3 rounded-full"></span>
            热门推荐
          </h2>
          <router-link
            to="/games"
            class="text-cyan-400 hover:text-cyan-300 transition-colors flex items-center gap-1"
          >
            <span>查看全部</span>
            <svg
              class="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M9 5l7 7-7 7"
              />
            </svg>
          </router-link>
        </div>

        <div
          v-if="loading"
          class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          <div v-for="i in 6" :key="i" class="glass-card p-4 animate-pulse">
            <div class="aspect-[2/3] bg-slate-700 rounded-lg mb-4"></div>
            <div class="h-4 bg-slate-700 rounded mb-2"></div>
            <div class="h-4 bg-slate-700 rounded w-2/3"></div>
          </div>
        </div>

        <div
          v-else
          class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          <router-link
            v-for="game in featuredGames"
            :key="game.id"
            :to="`/game/${game.id}`"
            class="glass-card-hover group overflow-hidden"
          >
            <div class="aspect-[2/3] relative overflow-hidden">
              <img
                :src="game.cover_image"
                :alt="game.name"
                class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
              />
              <div v-if="game.discount < 1" class="absolute top-3 left-3">
                <span class="badge badge-discount"
                  >-{{ Math.round((1 - game.discount) * 100) }}%</span
                >
              </div>
              <div v-if="game.is_featured" class="absolute top-3 right-3">
                <span class="badge badge-featured">热门</span>
              </div>
            </div>
            <div class="p-4">
              <h3
                class="text-lg font-semibold text-white mb-2 group-hover:text-cyan-400 transition-colors"
              >
                {{ game.name }}
              </h3>
              <div class="flex items-center justify-between">
                <span class="text-sm text-slate-400">{{ game.category }}</span>
                <div class="text-right">
                  <span
                    v-if="game.original_price > game.price"
                    class="price-original mr-2"
                  >
                    ¥{{ (game.original_price / 100).toFixed(2) }}
                  </span>
                  <span class="price-tag text-lg">
                    {{
                      game.price === 0
                        ? "免费"
                        : `¥${(game.price / 100).toFixed(2)}`
                    }}
                  </span>
                </div>
              </div>
            </div>
          </router-link>
        </div>
      </div>
    </section>

    <!-- 特色区域 -->
    <section
      class="py-16 px-4 bg-gradient-to-b from-transparent to-slate-900/50"
    >
      <div class="max-w-7xl mx-auto">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div class="glass-card p-6 text-center hud-border">
            <div
              class="w-16 h-16 mx-auto mb-4 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-xl flex items-center justify-center"
            >
              <svg
                class="w-8 h-8 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"
                />
              </svg>
            </div>
            <h3 class="text-xl font-semibold text-white mb-2">正版保障</h3>
            <p class="text-slate-400">所有游戏均为正版授权，安全可靠</p>
          </div>

          <div class="glass-card p-6 text-center hud-border">
            <div
              class="w-16 h-16 mx-auto mb-4 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-xl flex items-center justify-center"
            >
              <svg
                class="w-8 h-8 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M13 10V3L4 14h7v7l9-11h-7z"
                />
              </svg>
            </div>
            <h3 class="text-xl font-semibold text-white mb-2">即买即玩</h3>
            <p class="text-slate-400">支付完成后立即获取游戏激活码</p>
          </div>

          <div class="glass-card p-6 text-center hud-border">
            <div
              class="w-16 h-16 mx-auto mb-4 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-xl flex items-center justify-center"
            >
              <svg
                class="w-8 h-8 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M18.364 5.636l-3.536 3.536m0 5.656l3.536 3.536M9.172 9.172L5.636 5.636m3.536 9.192l-3.536 3.536M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-5 0a4 4 0 11-8 0 4 4 0 018 0z"
                />
              </svg>
            </div>
            <h3 class="text-xl font-semibold text-white mb-2">售后无忧</h3>
            <p class="text-slate-400">专业客服团队，7x24小时在线支持</p>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { gameApi } from "../api";
import { useUserStore } from "../stores/user";

const userStore = useUserStore();
const featuredGames = ref([]);
const loading = ref(true);

onMounted(async () => {
  try {
    const res = await gameApi.getFeatured(6);
    featuredGames.value = res.data || [];
  } catch (e) {
    console.error("获取推荐游戏失败", e);
  } finally {
    loading.value = false;
  }
});
</script>
