<!--
  @file home.vue
  @layer L1 表现层
  @description 路由页面源文件：home.vue
  @software 萌萌识字移动应用软件 V1.0
  @copyright Copyright (c) 2026 陶流昌. All Rights Reserved.
-->
<template>
	<view class="page tab-page-shell home-page tab-root-page" :style="tabPageStyle">
		<meng-tab-hero
			:status-bar-px="statusBarHeight"
			title="萌萌识字"
			:subtitle="heroSubtitle"
			:avatar-pose="mascotFallback ? 'book' : 'happy'"
			@avatar-error="onMascotError"
		>
			<template #actions>
				<view class="tab-hero-chip" @click="goSettings">
					<text class="tab-hero-chip-text">教材</text>
				</view>
			</template>
		</meng-tab-hero>

		<view class="tab-dock-overlap home-main">
			<view class="daily-banner" @click="goDaily">
				<image class="daily-banner-bg" :src="assets.entry.daily" mode="aspectFit" />
				<view class="daily-banner-body">
					<view class="daily-banner-text">
						<text class="daily-banner-kicker">今天练什么</text>
						<text class="daily-banner-title">今日继续学</text>
						<text class="daily-banner-desc clamp-2">{{ dailyDesc }}</text>
					</view>
					<view class="daily-banner-btn">
						<text class="daily-banner-btn-text">{{ dailyBtnLabel }}</text>
					</view>
				</view>
			</view>

			<view class="quick-grid">
				<view class="quick-tile" @click="goTextbook">
					<view class="quick-icon-ring quick-icon-ring--green">
						<image class="quick-icon" :src="assets.entry.textbook" mode="aspectFit" />
					</view>
					<text class="quick-label">课本同步</text>
				</view>
				<view class="quick-tile" @click="goWritePractice">
					<view class="quick-icon-ring quick-icon-ring--accent">
						<image class="quick-icon" :src="assets.entry.strokeLab" mode="aspectFit" />
					</view>
					<text class="quick-label">写字练习</text>
				</view>
				<view class="quick-tile" @click="goGame">
					<view class="quick-icon-ring quick-icon-ring--yellow">
						<image class="quick-icon" :src="assets.entry.game" mode="aspectFit" />
					</view>
					<text class="quick-label">气球营</text>
				</view>
			</view>

			<meng-ad-banner placement="home_banner" mock-title="和萌萌一起，每天识字一点点" />
		</view>
	</view>
</template>

<script>
import { getCurriculumSummary } from '@/repositories/curriculum-repository.js'
import { buildEncourageText } from '@/services/reward-service.js'
import { startTextbookLearning } from '@/modules/literacy/usecases/start-textbook-learning.js'
import { startWritePractice } from '@/modules/literacy/usecases/start-write-practice.js'
import { startLiteracyGame } from '@/modules/literacy/usecases/start-literacy-game.js'
import { startDailyTraining } from '@/modules/literacy/usecases/start-daily-training.js'
import { getCurriculumPrefs, formatGradeSemesterLabel } from '@/utils/curriculum-storage.js'
import { countLearnedCharsForCurriculumPrefs } from '@/utils/user-progress-storage.js'
import { buildDailyTrainingPlan, formatDailyPlanHomeSummary } from '@/services/daily-training-service.js'
import tabMain from '@/mixins/tab-main-page.js'
import MengTabHero from '@/components/meng-tab-hero.vue'
import MengAdBanner from '@/components/meng-ad-banner.vue'
import { MENG_ASSETS } from '@/utils/mengmeng-assets.js'
import {
	MENG_VOICE,
	playMengmengVoice,
	playMengmengVoiceOnce,
	stopMengmengVoice
} from '@/utils/mengmeng-voice.js'

export default {
	components: { MengTabHero, MengAdBanner },
	mixins: [tabMain],
	data() {
		return {
			assets: MENG_ASSETS,
			summary: '',
			encourageText: '',
			dailyDesc: '加载今日练习…',
			dailyBtnLabel: '开始练习',
			textbookVolumeLabel: '',
			mascotFallback: false,
			_welcomeTimer: null
		}
	},
	computed: {
		heroSubtitle() {
			const daily = String(this.dailyDesc || '').trim()
			if (daily && daily !== '加载今日练习…' && !daily.includes('加载失败')) {
				return daily
			}
			const vol = String(this.textbookVolumeLabel || '').trim()
			if (vol) return `${vol} · 跟着课本轻松识字`
			return this.encourageText || '和萌萌一起学汉字'
		}
	},
	onReady() {
		this.scheduleWelcomeVoice()
	},
	onShow() {
		this.setTabBarIndex(0)
		this.refresh()
		this.scheduleWelcomeVoice()
	},
	onHide() {
		if (this._welcomeTimer != null) {
			clearTimeout(this._welcomeTimer)
			this._welcomeTimer = null
		}
		stopMengmengVoice()
	},
	methods: {
		scheduleWelcomeVoice() {
			if (this._welcomeTimer != null) {
				clearTimeout(this._welcomeTimer)
			}
			// App 首屏：等页面与音频上下文就绪后再播，避免 onShow 过早或被 onHide 打断
			this._welcomeTimer = setTimeout(() => {
				this._welcomeTimer = null
				playMengmengVoiceOnce(MENG_VOICE.GLOBAL_WELCOME, 'meng_voice_once_global_welcome_v2', {
					debounceMs: 0
				}).then((ok) => {
					if (!ok) {
						console.warn('[home] global_welcome not played')
					}
				})
			}, 520)
		},
		onMascotError() {
			this.mascotFallback = true
		},
		async refresh() {
			this.summary = getCurriculumSummary()
			this.textbookVolumeLabel = formatGradeSemesterLabel(getCurriculumPrefs())
			const p = getCurriculumPrefs()
			const learned = countLearnedCharsForCurriculumPrefs(p)
			try {
				const plan = await buildDailyTrainingPlan(p)
				const summary = formatDailyPlanHomeSummary(plan, learned)
				this.dailyDesc = summary.desc
				this.dailyBtnLabel = summary.btnLabel
			} catch (e) {
				console.warn('[home] daily plan', e)
				this.dailyDesc = '今日练习加载失败，点我重试'
				this.dailyBtnLabel = '重试'
			}
			this.encourageText = buildEncourageText({ remain: 5 })
		},
		goSettings() {
			uni.navigateTo({ url: '/pages/settings/curriculum' })
		},
		goWritePractice() {
			playMengmengVoice(MENG_VOICE.HOME_STROKE_LAB, { debounceMs: 200 }).catch(() => {})
			void startWritePractice()
		},
		goTextbook() {
			startTextbookLearning()
		},
		goGame() {
			startLiteracyGame()
		},
		goDaily() {
			if (this.dailyBtnLabel === '去设置') {
				uni.navigateTo({ url: '/pages/settings/curriculum' })
				return
			}
			playMengmengVoice(MENG_VOICE.HOME_DAILY, { debounceMs: 200 }).catch(() => {})
			startDailyTraining()
		}
	}
}
</script>

<style scoped>
.home-page {
	box-sizing: border-box;
}

.home-main {
	padding-bottom: 8rpx;
}

/* 今日继续学主卡 */
.daily-banner {
	position: relative;
	display: flex;
	flex-direction: row;
	align-items: stretch;
	min-height: 152rpx;
	margin-bottom: 20rpx;
	padding: 20rpx 20rpx 20rpx 0;
	border-radius: 28rpx;
	background: #ffd4b8;
	border: 2rpx solid rgba(232, 122, 74, 0.22);
	box-shadow: 0 10rpx 28rpx var(--meng-shadow-warm);
	overflow: hidden;
}

.daily-banner-bg {
	position: absolute;
	left: -8rpx;
	bottom: -12rpx;
	width: 200rpx;
	height: 200rpx;
	opacity: 0.92;
	pointer-events: none;
}

.daily-banner-body {
	position: relative;
	z-index: 1;
	flex: 1;
	display: flex;
	flex-direction: row;
	align-items: center;
	gap: 12rpx;
	padding-left: 168rpx;
	min-width: 0;
}

.daily-banner-text {
	flex: 1;
	min-width: 0;
}

.daily-banner-kicker {
	display: block;
	font-size: 20rpx;
	font-weight: 700;
	color: var(--meng-accent-solid);
	letter-spacing: 2rpx;
}

.daily-banner-title {
	display: block;
	font-size: 34rpx;
	font-weight: 800;
	color: var(--meng-chocolate);
	margin-top: 4rpx;
}

.daily-banner-desc {
	display: block;
	margin-top: 6rpx;
	font-size: 22rpx;
	color: var(--meng-text-secondary);
	line-height: 1.4;
}

.clamp-2 {
	display: -webkit-box;
	-webkit-box-orient: vertical;
	-webkit-line-clamp: 2;
	overflow: hidden;
}

.daily-banner-btn {
	flex-shrink: 0;
	padding: 14rpx 22rpx;
	border-radius: 999rpx;
	background: var(--meng-accent-solid);
	box-shadow: 0 6rpx 16rpx var(--meng-shadow-warm);
}

.daily-banner-btn-text {
	font-size: 24rpx;
	font-weight: 800;
	color: #fff;
	white-space: nowrap;
}

.quick-grid {
	display: flex;
	flex-direction: row;
	gap: 12rpx;
	margin-bottom: 18rpx;
}

.quick-tile {
	flex: 1;
	display: flex;
	flex-direction: column;
	align-items: center;
	padding: 16rpx 6rpx 14rpx;
	border-radius: 22rpx;
	background: var(--meng-card-solid);
	border: 1rpx solid var(--meng-border);
	box-shadow: 0 4rpx 16rpx var(--meng-shadow);
}

.quick-tile:active {
	opacity: 0.9;
}

.quick-icon-ring {
	width: 64rpx;
	height: 64rpx;
	border-radius: 20rpx;
	display: flex;
	align-items: center;
	justify-content: center;
	margin-bottom: 8rpx;
}

.quick-icon-ring--green {
	background: var(--meng-leaf-soft);
}

.quick-icon-ring--accent {
	background: rgba(255, 200, 180, 0.45);
}

.quick-icon-ring--yellow {
	background: #fff4d8;
}

.quick-icon {
	width: 48rpx;
	height: 48rpx;
}

.quick-label {
	font-size: 22rpx;
	font-weight: 700;
	color: var(--meng-text-secondary);
}
</style>
