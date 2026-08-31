"""
Attack Vector Definitions for Red Team Fraud Simulation
Defines formal attack taxonomy configurations for generating adversarial transaction patterns.
Covers 12 novel GenAI-powered fraud attack vectors across all payment channels.
"""

import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass, field
from enum import Enum


class AttackType(Enum):
    """Enumeration of 12 GenAI-powered fraud attack types."""
    LLM_ORCHESTRATED_DRIP = "llm_orchestrated_drip"
    ADAPTIVE_GEO_HOPPING = "adaptive_geo_hopping"
    SYNTHETIC_ACCOUNT_AGING = "synthetic_account_aging"
    DEEPFAKE_VOICE_AUTH = "deepfake_voice_auth"
    AI_MERCHANT_FRONTS = "ai_merchant_fronts"
    PROMPT_INJECTION_CHARGEBACK = "prompt_injection_chargeback"
    BEHAVIORAL_BIOMETRIC_MIMICRY = "behavioral_biometric_mimicry"
    MULTI_WALLET_LAYERING = "multi_wallet_layering"
    REALTIME_BIN_PROBING = "realtime_bin_probing"
    SYNTHETIC_IDENTITY_FUSION = "synthetic_identity_fusion"
    ADVERSARIAL_TX_PERTURBATION = "adversarial_tx_perturbation"
    COLLUSION_NETWORK = "collusion_network"


@dataclass
class AttackConfig:
    """Configuration for a specific attack vector."""
    name: str
    description: str
    parameters: Dict[str, any]
    detection_difficulty: str  # "low", "medium", "high"
    typical_velocity: str  # "slow", "medium", "fast"
    channel: str  # Payment channel targeted
    genai_element: str  # How GenAI is used in this attack
    real_world_impact: str  # Real-world feasibility note
    mitre_mapping: str = ""  # MITRE ATT&CK-style mapping


class AttackVectorLibrary:
    """Library of 12 predefined GenAI-powered attack vectors for fraud simulation."""

    def __init__(self):
        self.attack_configs = {
            AttackType.LLM_ORCHESTRATED_DRIP: self._get_drip_attack_config(),
            AttackType.ADAPTIVE_GEO_HOPPING: self._get_geo_hopping_config(),
            AttackType.SYNTHETIC_ACCOUNT_AGING: self._get_account_aging_config(),
            AttackType.DEEPFAKE_VOICE_AUTH: self._get_deepfake_voice_config(),
            AttackType.AI_MERCHANT_FRONTS: self._get_merchant_fronts_config(),
            AttackType.PROMPT_INJECTION_CHARGEBACK: self._get_prompt_injection_config(),
            AttackType.BEHAVIORAL_BIOMETRIC_MIMICRY: self._get_biometric_mimicry_config(),
            AttackType.MULTI_WALLET_LAYERING: self._get_multi_wallet_config(),
            AttackType.REALTIME_BIN_PROBING: self._get_bin_probing_config(),
            AttackType.SYNTHETIC_IDENTITY_FUSION: self._get_synthetic_identity_config(),
            AttackType.ADVERSARIAL_TX_PERTURBATION: self._get_adversarial_perturbation_config(),
            AttackType.COLLUSION_NETWORK: self._get_collusion_network_config(),
        }

    # ─────────────────────────────────────────────
    # Original 3 attack vectors (enhanced)
    # ─────────────────────────────────────────────

    def _get_drip_attack_config(self) -> AttackConfig:
        """
        LLM-Orchestrated Drip Attacks
        Sub-threshold, high-frequency micro-transactions designed to evade detection.
        The LLM dynamically adjusts amounts and timing based on observed monitoring thresholds.
        """
        return AttackConfig(
            name="LLM-Orchestrated Drip Attack",
            description=(
                "AI-coordinated micro-transactions below typical fraud thresholds, "
                "executed at high frequency to gradually accumulate funds while "
                "evading detection systems. The LLM monitors rejection patterns "
                "and dynamically lowers amounts to stay under the radar."
            ),
            parameters={
                "amount_range": (1.0, 15.0),
                "frequency_range": (10, 30),
                "duration_hours": (2, 8),
                "threshold_awareness": True,
                "user_id_spoofing": True,
                "merchant_diversity": "high",
                "adaptive_amount_decay": 0.95,
            },
            detection_difficulty="high",
            typical_velocity="medium",
            channel="Card-present / Card-not-present",
            genai_element="LLM coordinates timing and amount selection to stay below monitoring thresholds; adapts in real-time to rejection signals.",
            real_world_impact="Drip attacks aggregate $50-500 per compromised card before detection. At scale across thousands of cards, losses compound rapidly.",
            mitre_mapping="T1565.001 – Data Manipulation: Stored Data",
        )

    def _get_geo_hopping_config(self) -> AttackConfig:
        """
        Adaptive Geo-Hopping
        Rapid coordinate shifts mimicking international spoofing patterns.
        AI selects geo-patterns that mimic plausible real travel itineraries.
        """
        return AttackConfig(
            name="Adaptive Geo-Hopping Attack",
            description=(
                "Rapid geographic location changes simulating international "
                "travel or VPN/proxy usage. The AI model selects location sequences "
                "that align with real flight routes and travel patterns to bypass "
                "geo-fencing and velocity checks."
            ),
            parameters={
                "location_change_frequency": (5, 15),
                "distance_range_km": (500, 10000),
                "coordinate_precision": "high",
                "country_count": (3, 8),
                "ip_rotation": True,
                "timezone_manipulation": True,
                "plausible_route_mode": True,
            },
            detection_difficulty="medium",
            typical_velocity="fast",
            channel="Card-not-present / E-commerce",
            genai_element="AI selects geo-coordinate sequences that mimic real airline routes and travel itineraries, making velocity checks appear normal.",
            real_world_impact="Geo-hopping is a top-5 CNP fraud vector. Combined with proxy/VPN rotation, it evades most geolocation-based rules.",
        )

    def _get_account_aging_config(self) -> AttackConfig:
        """
        Synthetic Account Aging
        Gradual limit-raising followed by sudden exfiltration.
        ML model generates behavior patterns that build trust scores over time.
        """
        return AttackConfig(
            name="Synthetic Account Aging Attack",
            description=(
                "Long-term account building with gradual limit increases "
                "followed by sudden large-scale fund exfiltration. An ML model "
                "generates realistic spending patterns during the 'aging' phase "
                "to build trust and increase credit limits."
            ),
            parameters={
                "building_period_days": (30, 180),
                "gradual_increase_factor": 1.1,
                "initial_amount_range": (50, 200),
                "exfiltration_multiplier": (10, 50),
                "trust_building_behavior": True,
                "sudden_exfiltration_trigger": "threshold_breach",
                "payment_history_score_target": 750,
            },
            detection_difficulty="high",
            typical_velocity="slow",
            channel="Account takeover / Credit",
            genai_element="ML generates months of realistic spending behavior that passes behavioral analytics and raises internal trust scores.",
            real_world_impact="Bust-out fraud causes $1-5B in annual losses. Account aging makes it nearly impossible to detect until exfiltration.",
        )

    # ─────────────────────────────────────────────
    # 9 NEW novel GenAI-powered attack vectors
    # ─────────────────────────────────────────────

    def _get_deepfake_voice_config(self) -> AttackConfig:
        """
        Deepfake Voice Auth Bypass
        GenAI clones cardholder voice to bypass phone-based verification and IVR systems.
        """
        return AttackConfig(
            name="Deepfake Voice Auth Bypass",
            description=(
                "Uses generative voice-cloning models (e.g. VALL-E, Bark) to replicate "
                "a cardholder's voice from public audio sources (social media, podcasts). "
                "The cloned voice is used to pass IVR voice-verification, call-center "
                "identity checks, and voice-biometric MFA on banking apps."
            ),
            parameters={
                "voice_clone_confidence": (0.85, 0.98),
                "call_duration_seconds": (30, 180),
                "auth_challenge_bypass_rate": 0.7,
                "amount_range": (500, 5000),
                "target_channel": "phone_ivr",
                "social_media_scrape_depth": "high",
                "real_time_synthesis": True,
            },
            detection_difficulty="high",
            typical_velocity="medium",
            channel="Call center / IVR / Voice banking",
            genai_element="Voice-cloning TTS models synthesize real-time responses to IVR challenges using 3-10 seconds of reference audio.",
            real_world_impact="Voice biometrics are used by 25%+ of tier-1 banks. A single bypass can authorize wire transfers or address changes.",
        )

    def _get_merchant_fronts_config(self) -> AttackConfig:
        """
        AI-Generated Merchant Fronts
        LLM creates fake merchant storefronts with realistic documentation to pass acquirer onboarding.
        """
        return AttackConfig(
            name="AI-Generated Merchant Fronts",
            description=(
                "Uses LLMs and image generators to create convincing fake merchant "
                "storefronts, business documentation, product catalogs, and review profiles. "
                "These fronts pass acquirer KYB (Know Your Business) checks and are used "
                "to process fraudulent transactions or launder funds through fabricated sales."
            ),
            parameters={
                "storefront_realism_score": (0.8, 0.95),
                "fake_product_count": (20, 200),
                "review_generation_count": (50, 500),
                "monthly_volume_target": (10000, 100000),
                "kyb_bypass_rate": 0.6,
                "mcc_category": "5999",
                "chargeback_rate_target": 0.008,
            },
            detection_difficulty="high",
            typical_velocity="slow",
            channel="Merchant fraud / Acquirer onboarding",
            genai_element="LLMs generate business plans, product descriptions, and fake reviews. Diffusion models create product images and store branding.",
            real_world_impact="Merchant fraud accounts for ~20% of card scheme losses. AI-generated fronts can survive months before detection.",
        )

    def _get_prompt_injection_config(self) -> AttackConfig:
        """
        Prompt-Injection Chargebacks
        LLM crafts dispute narratives that bypass NLP-based chargeback triage systems.
        """
        return AttackConfig(
            name="Prompt-Injection Chargeback Fraud",
            description=(
                "Exploits the fact that many issuers now use NLP/LLM-based systems to "
                "auto-triage chargeback disputes. The attacker uses prompt-injection "
                "techniques within dispute narratives to manipulate the triage model into "
                "auto-approving fraudulent chargebacks (friendly fraud at scale)."
            ),
            parameters={
                "narrative_sophistication": "high",
                "injection_technique": "indirect",
                "amount_range": (100, 2000),
                "dispute_reason_code": "13.1",
                "auto_approval_target_rate": 0.5,
                "escalation_avoidance": True,
                "batch_size": (5, 20),
            },
            detection_difficulty="medium",
            typical_velocity="medium",
            channel="Dispute / Chargeback / Issuer systems",
            genai_element="LLM crafts dispute text with embedded prompt-injection payloads that manipulate NLP triage classifiers into favorable outcomes.",
            real_world_impact="Chargeback fraud costs merchants $117B+ annually. Automated triage creates a new attack surface for prompt injection.",
        )

    def _get_biometric_mimicry_config(self) -> AttackConfig:
        """
        Behavioral Biometric Mimicry
        GAN mimics typing cadence, swipe patterns, and device-hold angles to bypass behavioral auth.
        """
        return AttackConfig(
            name="Behavioral Biometric Mimicry",
            description=(
                "Uses a GAN trained on leaked or scraped behavioral data to replicate "
                "a target user's typing cadence, touchscreen swipe patterns, device-hold "
                "angles, and navigation habits. This bypasses behavioral biometric "
                "authentication layers used in mobile banking and payment apps."
            ),
            parameters={
                "typing_cadence_match": (0.8, 0.95),
                "swipe_pattern_match": (0.75, 0.92),
                "device_hold_angle_match": (0.7, 0.9),
                "amount_range": (200, 3000),
                "session_duration_minutes": (2, 15),
                "training_data_requirement_kb": 50,
                "real_time_adaptation": True,
            },
            detection_difficulty="high",
            typical_velocity="medium",
            channel="Mobile payments / Banking apps",
            genai_element="GAN generates synthetic behavioral signals (keystroke dynamics, touch pressure, accelerometer data) that match the legitimate user's profile.",
            real_world_impact="Behavioral biometrics are a growing 2FA layer. Mimicry attacks undermine the entire trust model of passive authentication.",
        )

    def _get_multi_wallet_config(self) -> AttackConfig:
        """
        Multi-Wallet Layering
        AI orchestrates cross-wallet fund hops to launder proceeds through digital wallets.
        """
        return AttackConfig(
            name="Multi-Wallet Layering",
            description=(
                "Uses an AI orchestrator to rapidly move stolen funds through a chain "
                "of digital wallets (PayPal, Venmo, Cash App, crypto on-ramps) in amounts "
                "that stay below individual platform monitoring thresholds. The AI selects "
                "timing and wallet sequences to maximize obfuscation."
            ),
            parameters={
                "wallet_chain_length": (3, 8),
                "amount_per_hop": (50, 500),
                "timing_jitter_seconds": (30, 300),
                "platform_diversity": "high",
                "crypto_offramp_probability": 0.4,
                "total_laundered_amount": (1000, 20000),
                "dormant_wallet_age_days": (30, 365),
            },
            detection_difficulty="medium",
            typical_velocity="fast",
            channel="Digital wallets / P2P payments / Crypto",
            genai_element="RL agent optimizes wallet hop sequences, amounts, and timing to minimize cross-platform detection probability.",
            real_world_impact="Cross-platform laundering exploits fragmented monitoring. No single platform sees the full chain.",
        )

    def _get_bin_probing_config(self) -> AttackConfig:
        """
        Real-Time BIN Probing
        ML rapidly probes valid BIN ranges with micro-authorization attempts.
        """
        return AttackConfig(
            name="Real-Time BIN Probing",
            description=(
                "Uses an ML model to rapidly test card numbers generated from valid BIN "
                "ranges against low-value authorization endpoints (e.g. $0.01 auth holds, "
                "donation pages). The model learns which BINs have active cards and valid "
                "CVVs, building a hot-list for subsequent full-value fraud."
            ),
            parameters={
                "probe_amount": (0.01, 1.00),
                "probe_rate_per_minute": (100, 500),
                "bin_range_width": (1000, 9999),
                "success_threshold": 0.02,
                "target_endpoint_type": "donation_page",
                "cvv_brute_force": True,
                "expiry_sweep_months": 24,
            },
            detection_difficulty="low",
            typical_velocity="fast",
            channel="Card testing / E-commerce",
            genai_element="ML model learns BIN validity patterns and optimizes probing order to maximize hit rate while minimizing detection.",
            real_world_impact="BIN attacks are a precursor to large-scale CNP fraud. A validated card list sells for $5-50 per card on dark markets.",
        )

    def _get_synthetic_identity_config(self) -> AttackConfig:
        """
        Synthetic Identity Fusion
        GAN generates PII combinations that pass KYC/identity verification checks.
        """
        return AttackConfig(
            name="Synthetic Identity Fusion",
            description=(
                "Uses GANs and LLMs to generate synthetic identities by fusing real and "
                "fake PII (e.g. real SSN from a minor + AI-generated name/address/photo). "
                "These synthetic identities pass automated KYC checks, open accounts, "
                "build credit history, and eventually bust out."
            ),
            parameters={
                "identity_components": ["ssn", "name", "address", "dob", "photo"],
                "kyc_bypass_rate": (0.5, 0.8),
                "credit_building_months": (6, 24),
                "max_credit_line": (5000, 50000),
                "bust_out_percentage": 0.85,
                "photo_generation_model": "stylegan3",
                "document_forgery_quality": "high",
            },
            detection_difficulty="high",
            typical_velocity="slow",
            channel="Account opening / Credit applications",
            genai_element="GANs generate realistic face photos and ID documents. LLMs create consistent backstory data that passes automated KYC.",
            real_world_impact="Synthetic identity fraud is the fastest-growing financial crime in the US, causing ~$6B in annual losses.",
        )

    def _get_adversarial_perturbation_config(self) -> AttackConfig:
        """
        Adversarial Transaction Perturbation
        GAN perturbs transaction features to land inside the normal distribution of the detection model.
        """
        return AttackConfig(
            name="Adversarial Transaction Perturbation",
            description=(
                "Uses a trained GAN or gradient-based adversarial attack to slightly perturb "
                "the features of fraudulent transactions (amount, timing, location, MCC) so "
                "they fall within the 'normal' distribution learned by the fraud detection model. "
                "This is a direct model-evasion attack."
            ),
            parameters={
                "perturbation_budget_epsilon": (0.01, 0.1),
                "target_model_type": "autoencoder",
                "attack_method": "fgsm_adapted",
                "amount_perturbation_range": (0.95, 1.05),
                "timing_shift_seconds": (-300, 300),
                "location_shift_km": (0.1, 5.0),
                "evasion_success_rate": (0.6, 0.9),
            },
            detection_difficulty="high",
            typical_velocity="fast",
            channel="Model evasion / Any payment rail",
            genai_element="GAN learns the decision boundary of the fraud detection model and generates perturbations that push fraudulent samples into the normal region.",
            real_world_impact="Adversarial ML attacks on fraud models are an emerging threat. Models retrained without adversarial examples are highly vulnerable.",
        )

    def _get_collusion_network_config(self) -> AttackConfig:
        """
        Collusion Network Attack
        Multi-agent RL coordinates a ring of colluding accounts in P2P payment networks.
        """
        return AttackConfig(
            name="Collusion Network Attack",
            description=(
                "Uses multi-agent reinforcement learning to coordinate a network of "
                "seemingly independent accounts that collectively execute fraud. Each "
                "account in the ring performs legitimate-looking transactions, but the "
                "aggregate pattern constitutes money laundering or bust-out fraud."
            ),
            parameters={
                "network_size": (5, 30),
                "transaction_frequency_per_node": (1, 5),
                "amount_range_per_hop": (20, 200),
                "network_topology": "small_world",
                "coordination_lag_hours": (1, 24),
                "legitimate_tx_ratio": 0.7,
                "total_exfiltration_target": (5000, 50000),
                "account_age_variance_days": (30, 365),
            },
            detection_difficulty="medium",
            typical_velocity="medium",
            channel="P2P payments / Account networks",
            genai_element="Multi-agent RL optimizes the transaction graph so that no individual account triggers velocity or amount alerts, while the collective drains funds.",
            real_world_impact="Network-based fraud is hard to detect with per-account rules. Graph analytics are needed but many issuers lack this capability.",
        )

    # ─────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────

    def get_attack_config(self, attack_type: AttackType) -> AttackConfig:
        """Get configuration for a specific attack type."""
        return self.attack_configs[attack_type]

    def generate_attack_parameters(self, attack_type: AttackType) -> Dict[str, any]:
        """Generate randomized parameters for attack simulation."""
        config = self.get_attack_config(attack_type)
        params = {}

        for key, value in config.parameters.items():
            if isinstance(value, tuple) and len(value) == 2:
                if all(isinstance(v, float) for v in value):
                    params[key] = np.random.uniform(value[0], value[1])
                elif all(isinstance(v, int) for v in value):
                    params[key] = np.random.randint(value[0], value[1] + 1)
                else:
                    params[key] = np.random.uniform(float(value[0]), float(value[1]))
            else:
                params[key] = value

        return params

    def get_all_attack_types(self) -> List[AttackType]:
        """Get list of all available attack types."""
        return list(self.attack_configs.keys())

    def get_attack_summary(self) -> List[Dict]:
        """Get a summary of all attacks for the UI."""
        summaries = []
        for attack_type in AttackType:
            config = self.attack_configs[attack_type]
            summaries.append({
                "id": attack_type.value,
                "name": config.name,
                "description": config.description,
                "detection_difficulty": config.detection_difficulty,
                "typical_velocity": config.typical_velocity,
                "channel": config.channel,
                "genai_element": config.genai_element,
                "real_world_impact": config.real_world_impact,
            })
        return summaries

    def simulate_attack_sequence(self, attack_type: AttackType,
                                 num_transactions: int = 100) -> List[Dict]:
        """
        Generate a synthetic attack sequence based on attack type.

        Args:
            attack_type: Type of attack to simulate
            num_transactions: Number of transactions in the attack sequence

        Returns:
            List of transaction dictionaries with attack characteristics
        """
        params = self.generate_attack_parameters(attack_type)
        transactions = []

        base_time = np.random.randint(0, 86400)

        for i in range(num_transactions):
            transaction = {
                "transaction_id": f"ATTACK_{attack_type.value}_{i}",
                "attack_type": attack_type.value,
                "timestamp": base_time + i * np.random.randint(60, 3600),
                "amount": self._generate_amount(attack_type, params, i, num_transactions),
                "is_fraud": True,
                "attack_metadata": {k: (v if not isinstance(v, np.integer) else int(v))
                                    for k, v in params.items()
                                    if not isinstance(v, (list, dict))},
            }

            # Add attack-specific characteristics
            if attack_type == AttackType.LLM_ORCHESTRATED_DRIP:
                transaction["merchant_category_code"] = int(np.random.choice([5411, 5812, 5944]))
            elif attack_type == AttackType.ADAPTIVE_GEO_HOPPING:
                transaction["latitude"] = self._generate_geo_coordinate(params, i)
                transaction["longitude"] = self._generate_geo_coordinate(params, i, True)
            elif attack_type == AttackType.SYNTHETIC_ACCOUNT_AGING:
                transaction["is_exfiltration"] = i > num_transactions * 0.8
            elif attack_type == AttackType.DEEPFAKE_VOICE_AUTH:
                transaction["auth_method"] = "voice_biometric"
                transaction["voice_confidence"] = float(np.random.uniform(0.85, 0.98))
            elif attack_type == AttackType.AI_MERCHANT_FRONTS:
                transaction["merchant_category_code"] = 5999
                transaction["merchant_age_days"] = int(np.random.randint(30, 180))
            elif attack_type == AttackType.PROMPT_INJECTION_CHARGEBACK:
                transaction["dispute_reason"] = "merchandise_not_received"
                transaction["is_chargeback"] = True
            elif attack_type == AttackType.BEHAVIORAL_BIOMETRIC_MIMICRY:
                transaction["biometric_match_score"] = float(np.random.uniform(0.75, 0.95))
            elif attack_type == AttackType.MULTI_WALLET_LAYERING:
                wallets = ["paypal", "venmo", "cashapp", "zelle", "crypto"]
                transaction["source_wallet"] = np.random.choice(wallets)
                transaction["dest_wallet"] = np.random.choice(wallets)
            elif attack_type == AttackType.REALTIME_BIN_PROBING:
                transaction["is_probe"] = True
                transaction["bin_tested"] = f"{np.random.randint(400000, 500000)}"
            elif attack_type == AttackType.SYNTHETIC_IDENTITY_FUSION:
                transaction["identity_type"] = "synthetic"
                transaction["kyc_passed"] = np.random.random() < 0.7
            elif attack_type == AttackType.ADVERSARIAL_TX_PERTURBATION:
                transaction["perturbation_applied"] = True
                transaction["evasion_confidence"] = float(np.random.uniform(0.6, 0.95))
            elif attack_type == AttackType.COLLUSION_NETWORK:
                transaction["network_node_id"] = int(np.random.randint(0, 20))
                transaction["is_legitimate_cover"] = np.random.random() < 0.7

            transactions.append(transaction)

        return transactions

    def _generate_amount(self, attack_type: AttackType, params: Dict,
                        step: int, total_steps: int) -> float:
        """Generate transaction amount based on attack type and parameters."""

        if attack_type == AttackType.LLM_ORCHESTRATED_DRIP:
            # Micro-transactions with adaptive decay
            base = np.random.uniform(1.0, 15.0)
            decay = params.get("adaptive_amount_decay", 0.95)
            return base * (decay ** (step / 10))

        elif attack_type == AttackType.ADAPTIVE_GEO_HOPPING:
            return np.random.uniform(50, 500)

        elif attack_type == AttackType.SYNTHETIC_ACCOUNT_AGING:
            if step < total_steps * 0.8:
                initial = 100.0
                factor = params.get("gradual_increase_factor", 1.1)
                if isinstance(factor, (int, float)):
                    return initial * (factor ** (step / 10))
                return initial * (1.1 ** (step / 10))
            else:
                return np.random.uniform(2000, 10000)

        elif attack_type == AttackType.DEEPFAKE_VOICE_AUTH:
            return np.random.uniform(500, 5000)

        elif attack_type == AttackType.AI_MERCHANT_FRONTS:
            return np.random.uniform(30, 300)

        elif attack_type == AttackType.PROMPT_INJECTION_CHARGEBACK:
            return np.random.uniform(100, 2000)

        elif attack_type == AttackType.BEHAVIORAL_BIOMETRIC_MIMICRY:
            return np.random.uniform(200, 3000)

        elif attack_type == AttackType.MULTI_WALLET_LAYERING:
            return np.random.uniform(50, 500)

        elif attack_type == AttackType.REALTIME_BIN_PROBING:
            return np.random.uniform(0.01, 1.00)

        elif attack_type == AttackType.SYNTHETIC_IDENTITY_FUSION:
            if step < total_steps * 0.7:
                return np.random.uniform(20, 200)  # Building phase
            else:
                return np.random.uniform(1000, 10000)  # Bust-out phase

        elif attack_type == AttackType.ADVERSARIAL_TX_PERTURBATION:
            # Amount is perturbed to look normal
            base = np.random.uniform(30, 300)
            perturbation = np.random.uniform(0.95, 1.05)
            return base * perturbation

        elif attack_type == AttackType.COLLUSION_NETWORK:
            return np.random.uniform(20, 200)

        return np.random.uniform(10, 1000)

    def _generate_geo_coordinate(self, params: Dict, step: int,
                                is_longitude: bool = False) -> float:
        """Generate geographic coordinates for geo-hopping attacks."""
        base_lat = 40.7128
        base_lon = -74.0060

        hop_factor = step * 0.1
        lat_variation = np.random.uniform(-10, 10) * hop_factor
        lon_variation = np.random.uniform(-10, 10) * hop_factor

        if is_longitude:
            return base_lon + lon_variation
        else:
            return base_lat + lat_variation


# Singleton instance for easy access
attack_library = AttackVectorLibrary()