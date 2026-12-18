<!--
  @file me.vue
  @layer L1 表现层
  @description 路由页面源文件：me.vue
  @software 萌萌识字移动应用软件 V1.0
  @copyright Copyright (c) 2026 陶流昌. All Rights Reserved.
-->
<template>
	<view class="page tab-page-shell tab-root-page me-page" :style="tabPageStyle">
		<meng-tab-hero
			:status-bar-px="statusBarHeight"
			title="我的萌萌"
			:subtitle="summary"
			avatar-pose="wave"
		/>

		<view class="vip-status tab-dock-overlap" @click="goVip">
			<view class="vip-status-main">
				<text class="vip-status-title">{{ vipBannerTitle }}</text>
				<text class="vip-status-sub">{{ vipBannerSub }}</text>
			</view>
			<view class="vip-status-cta">
				<text class="vip-status-cta-text">{{ vipBannerCta }}</text>
			</view>
		</view>

		<view class="stat-row">
			<view class="stat-card" @click="goLearned">
				<text class="stat-num">{{ learnedCount }}</text>
				<text class="stat-label">已学字</text>
			</view>
			<view class="stat-card" @click="goWrongOften">
				<text class="stat-num">{{ wrongCount }}</text>
				<text class="stat-label">待复习</text>
			</view>
		</view>
		<view class="section-label">学习</view>
		<view class="list">
			<view class="item" @click="goReport">
				<text>家长报告</text>
				<text class="arrow">›</text>
			</view>
			<view class="item" @click="goMedals">
				<view class="item-main">
					<text>勋章墙</text>
					<text v-if="medalHint" class="item-subline">{{ medalHint }}</text>
				</view>
				<text class="arrow">›</text>
			</view>
			<view class="item" @click="goFamilyProfiles">
				<view class="item-main">
					<text>学习档案</text>
					<text v-if="profileHint" class="item-subline">{{ profileHint }}</text>
				</view>
				<text class="arrow">›</text>
			</view>
		</view>
		<view class="section-label">我的字库</view>
		<view class="list">
			<view class="item" @click="goLearned">
				<text>我学过的字库</text>
				<text class="arrow">›</text>
			</view>
			<view class="item item-sub" @click="goWrongOften">
				<text class="sub-indent">我经常错的</text>
				<text class="arrow">›</text>
			</view>
		</view>
		<view class="section-label section-label-spaced">家长专区</view>
		<view class="list list-gap">
			<view class="item" @click="goVip">
				<text>会员中心</text>
				<text class="arrow">›</text>
			</view>
			<view class="item" @click="goCurriculum">
				<text>教材与进度</text>
				<text class="arrow">›</text>
			</view>
			<view class="item" @click="goGuardian">
				<text>家长管理</text>
				<text class="arrow">›</text>
			</view>
			<view class="item" @click="goStroke">
				<text>笔顺实验室</text>
				<text class="arrow">›</text>
			</view>
		</view>
	</view>
</template>

<script>
import { formatCurriculumSummary, getCurriculumPrefs } from '@/utils/curriculum-storage.js'
import { getLearnedChars, getWrongChars } from '@/repositories/learning-repository.js'
import tabMain from '@/mixins/tab-main-page.js'
import MengTabHero from '@/components/meng-tab-hero.vue'
import {
	MENG_VOICE,
	playMengmengVoice,
	playMengmengVoiceOnce,
	stopMengmengVoice
} from '@/utils/mengmeng-voice.js'
import { syncWrongReviewState } from '@/utils/achievement-stats-storage.js'
import {
	getCurrentGrowthLevel,
	formatGrowthLevelLabel,
	countUnlockedMedals
} from '@/services/medal-service.js'
import { MEDAL_LIST } from '@/data/medals.js'
import { getActiveProfile, listLearningProfiles } from '@/utils/learning-profile-storage.js'
import { hasFamilyPlan } from '@/utils/vip-entitlements.js'
import { getVipExpireDateText, isVipActive } from '@/utils/vip.js'

export default {
	components: { MengTabHero },
	mixins: [tabMain],
	data() {
		return {
			summary: '',
			learnedCount: 0,
			wrongCount: 0,
			medalHint: '',
			profileHint: '',
			vipActive: false,
			vipExpireText: ''
		}
	},
	computed: {
		vipBannerTitle() {
			return this.vipActive ? '会员有效' : '开通会员'
		},
		vipBannerSub() {
			if (this.vipActive) {
				if (hasFamilyPlan()) {
					return this.vipExpireText
						? `家庭年卡 · 到期 ${this.vipExpireText}`
						: '家庭年卡生效中'
				}
				return this.vipExpireText ? `到期 ${this.vipExpireText}` : '会员权益生效中'
			}
			return '全年级字库 · 练写不限'
		},
		vipBannerCta() {
			return this.vipActive ? '管理' : '家长开通'
		}
	},
	onShow() {
		this.setTabBarIndex(3)
		this.summary = formatCurriculumSummary(getCurriculumPrefs())
		this.learnedCount = getLearnedChars().length
		this.wrongCount = getWrongChars().length
		syncWrongReviewState(this.wrongCount)
		this.vipActive = isVipActive()
		this.vipExpireText = getVipExpireDateText()
		const { current } = getCurrentGrowthLevel()
		const unlocked = countUnlockedMedals()
		this.medalHint = `${formatGrowthLevelLabel(current)} · ${unlocked}/${MEDAL_LIST.length} 枚`
		const active = getActiveProfile()
		const n = listLearningProfiles().length
		this.profileHint = hasFamilyPlan()
			? `${active?.name || '档案'} · 家庭 ${n}/2`
			: `${active?.name || '默认档案'}`
		playMengmengVoiceOnce(MENG_VOICE.ME_WELCOME).catch(() => {})
	},
	onHide() {
		stopMengmengVoice()
	},
	methods: {
		goReport() {
			uni.navigateTo({ url: '/pages/me/report' })
		},
		goMedals() {
			uni.navigateTo({ url: '/pages/me/medals' })
		},
		goFamilyProfiles() {
			uni.navigateTo({ url: '/pages/me/family-profiles' })
		},
		goCurriculum() {
			uni.navigateTo({ url: '/pages/settings/curriculum' })
		},
		goGuardian() {
			uni.navigateTo({ url: '/pages/settings/guardian' })
		},
		goVip() {
			uni.navigateTo({ url: '/pages/vip/vip' })
		},
		goStroke() {
			playMengmengVoice(MENG_VOICE.HOME_STROKE_LAB, { debounceMs: 160 }).catch(() => {})
			uni.navigateTo({ url: '/pages/tools/stroke' })
		},
		goLearned() {
			uni.navigateTo({ url: '/pages/me/learned' })
		},
		goWrongOften() {
			uni.navigateTo({ url: '/pages/me/wrong-often' })
		}
	}
}
</script>

<style scoped>
.vip-status {
	display: flex;
	flex-direction: row;
	align-items: center;
	gap: 16rpx;
	margin-bottom: 20rpx;
	padding: 22rpx 24rpx;
	border-radius: 24rpx;
	background: linear-gradient(135deg, #fff4e8 0%, #ffe8f4 100%);
	border: 2rpx solid rgba(232, 122, 74, 0.28);
	box-shadow: 0 8rpx 24rpx var(--meng-shadow);
}

.vip-status:active {
	opacity: 0.9;
}

.vip-status-main {
	flex: 1;
	min-width: 0;
}

.vip-status-title {
	display: block;
	font-size: 30rpx;
	font-weight: 800;
	color: var(--meng-chocolate, #5c3d2e);
	line-height: 1.25;
}

.vip-status-sub {
	display: block;
	margin-top: 4rpx;
	font-size: 22rpx;
	color: var(--meng-text-secondary, #6d5e52);
	line-height: 1.35;
}

.vip-status-cta {
	flex-shrink: 0;
	padding: 12rpx 22rpx;
	border-radius: 999rpx;
	background: var(--meng-accent-solid, #e87a4a);
}

.vip-status-cta-text {
	font-size: 24rpx;
	font-weight: 700;
	color: #fff;
	line-height: 1;
}

.stat-row {
	display: flex;
	flex-direction: row;
	margin-bottom: 24rpx;
	gap: 20rpx;
}

.stat-card {
	flex: 1;
	background: var(--meng-card-solid);
	border-radius: 24rpx;
	padding: 28rpx 20rpx;
	text-align: center;
	box-shadow: 0 8rpx 24rpx var(--meng-shadow);
	border: 1rpx solid var(--meng-border);
}

.stat-card:active {
	opacity: 0.88;
}

.stat-num {
	display: block;
	font-size: 44rpx;
	font-weight: 800;
	color: var(--meng-accent-solid);
	line-height: 1.1;
}

.stat-label {
	display: block;
	margin-top: 8rpx;
	font-size: 24rpx;
	color: var(--meng-text-muted);
}

.section-label {
	font-size: 26rpx;
	font-weight: 700;
	color: var(--meng-text-muted);
	margin-bottom: 12rpx;
	padding-left: 4rpx;
}

.section-label-spaced {
	margin-top: 28rpx;
}

.list {
	background: var(--meng-card-solid);
	border-radius: 24rpx;
	overflow: hidden;
	border: 1rpx solid var(--meng-border);
	box-shadow: 0 6rpx 20rpx var(--meng-shadow);
}

.list-gap {
	margin-bottom: 24rpx;
}

.item {
	display: flex;
	flex-direction: row;
	align-items: center;
	justify-content: space-between;
	padding: 28rpx 28rpx;
	border-bottom: 1rpx solid var(--meng-border);
	font-size: 30rpx;
	color: var(--meng-text);
}

.item:last-child {
	border-bottom: none;
}

.item-sub {
	padding-left: 40rpx;
}

.sub-indent {
	color: var(--meng-text-secondary);
}

.item-main {
	flex: 1;
	min-width: 0;
	display: flex;
	flex-direction: column;
	gap: 6rpx;
}

.item-subline {
	font-size: 22rpx;
	color: var(--meng-text-muted);
	line-height: 1.3;
}

.arrow {
	color: var(--meng-text-muted);
	font-size: 32rpx;
	margin-left: 12rpx;
}
</style>
