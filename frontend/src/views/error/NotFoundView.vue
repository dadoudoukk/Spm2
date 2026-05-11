<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

function goHome() {
  router.push('/portal/home')
}
</script>

<template>
  <div class="nfRoot">
    <div class="nfGlowLayer" aria-hidden="true" />
    <div class="nfContent">
      <div class="nfCode">404</div>
      <p class="nfSub">信号丢失，您已驶入未知深空</p>
      <el-button class="nfBtn" type="primary" @click="goHome">返回空间站</el-button>
    </div>
  </div>
</template>

<style scoped>
.nfRoot {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background-color: #050b14;
  background-image:
    radial-gradient(ellipse 90% 70% at 50% 0%, rgba(0, 242, 254, 0.16), transparent 58%),
    radial-gradient(ellipse 70% 55% at 15% 75%, rgba(0, 120, 200, 0.12), transparent 52%),
    radial-gradient(ellipse 60% 50% at 88% 60%, rgba(80, 0, 160, 0.1), transparent 48%),
    linear-gradient(165deg, #050b14 0%, #061222 45%, #050b14 100%);
}

.nfGlowLayer {
  position: absolute;
  inset: -40%;
  background:
    radial-gradient(circle at 30% 40%, rgba(0, 242, 254, 0.08) 0%, transparent 42%),
    radial-gradient(circle at 70% 55%, rgba(0, 180, 255, 0.06) 0%, transparent 45%);
  animation: nfPulse 9s ease-in-out infinite alternate;
  pointer-events: none;
}

@keyframes nfPulse {
  0% {
    opacity: 0.55;
    transform: scale(1) translate(0, 0);
  }
  100% {
    opacity: 1;
    transform: scale(1.08) translate(2%, -1%);
  }
}

.nfContent {
  position: relative;
  z-index: 1;
  text-align: center;
  padding: 32px 24px;
}

.nfCode {
  font-size: clamp(4.5rem, 18vw, 9rem);
  font-weight: 900;
  line-height: 1;
  letter-spacing: 0.12em;
  color: #00f2fe;
  text-shadow:
    0 0 20px rgba(0, 242, 254, 0.95),
    0 0 48px rgba(0, 200, 255, 0.65),
    0 0 96px rgba(0, 160, 255, 0.35);
  margin: 0 0 28px;
}

.nfSub {
  margin: 0 0 40px;
  font-size: 1.15rem;
  letter-spacing: 0.08em;
  color: #9ab0c8;
}

.nfBtn {
  height: 48px;
  padding: 0 36px;
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  border: none !important;
  color: #051018 !important;
  background: linear-gradient(90deg, #00c6ff 0%, #00f2fe 50%, #00e0ff 100%) !important;
  box-shadow:
    0 0 22px rgba(0, 242, 254, 0.65),
    0 0 44px rgba(0, 180, 255, 0.35),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
  transition: box-shadow 0.25s ease, transform 0.15s ease;
}

.nfBtn:hover {
  box-shadow:
    0 0 32px rgba(0, 242, 254, 0.85),
    0 0 64px rgba(0, 200, 255, 0.45),
    inset 0 1px 0 rgba(255, 255, 255, 0.5);
  transform: translateY(-2px);
}
</style>
