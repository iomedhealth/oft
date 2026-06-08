/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useRef } from 'react';
import { motion, useScroll, useTransform, useSpring, AnimatePresence } from 'motion/react';
import { 
  Shield, 
  Database, 
  Lock, 
  ArrowRight, 
  Zap, 
  Layers, 
  Github, 
  ExternalLink,
  CheckCircle2,
  Info,
  Fingerprint
} from 'lucide-react';

// --- Components ---

const Navbar = () => (
  <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-md border-b border-brand-gray/20">
    <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
      <div className="flex items-center gap-2">
        <div className="w-8 h-8 bg-brand-teal rounded-lg flex items-center justify-center">
          <Fingerprint className="text-white w-5 h-5" />
        </div>
        <span className="font-bold text-xl tracking-tight text-brand-dark">OMOP Federated Token (OFT)</span>
      </div>
      <div className="hidden md:flex items-center gap-8 text-sm font-medium text-brand-dark/70">
        <a href="#how-it-works" className="hover:text-brand-teal transition-colors">How it Works</a>
        <a href="#benefits" className="hover:text-brand-teal transition-colors">Benefits</a>
        <a href="https://iomed.health" target="_blank" rel="noopener noreferrer" className="flex items-center gap-1 text-brand-teal hover:underline">
          iomed.health
          <ExternalLink className="w-3 h-3" />
        </a>
      </div>
      <a 
        href="https://github.com/iomedhealth/oft" 
        target="_blank" 
        rel="noopener noreferrer"
        className="flex items-center gap-2 px-4 py-2 bg-brand-dark text-white rounded-full text-sm font-medium hover:bg-brand-dark/90 transition-all"
      >
        <Github className="w-4 h-4" />
        <span>GitHub</span>
      </a>
    </div>
  </nav>
);

const Hero = () => (
  <section className="relative min-h-screen flex flex-col items-center justify-center pt-20 px-6 overflow-hidden">
    {/* Background Pattern */}
    <div className="absolute inset-0 -z-10 opacity-5">
      <div className="absolute inset-0 bg-[radial-gradient(#38B2AC_1px,transparent_1px)] [background-size:40px_40px]" />
    </div>
    
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.8 }}
      className="text-center max-w-4xl"
    >
      <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-brand-teal/10 text-brand-teal text-xs font-bold uppercase tracking-widest mb-6">
        <Zap className="w-3 h-3" />
        <span>Privacy-First Data Linkage</span>
      </div>
      <h1 className="text-5xl md:text-7xl font-extrabold text-brand-dark tracking-tight leading-[1.1] mb-8">
        Federated Data, <br />
        <span className="text-brand-teal">Zero-Trust Privacy</span>
      </h1>
      <p className="text-xl text-brand-gray max-w-2xl mx-auto mb-10 leading-relaxed">
        Track patient journeys across institutions without ever sharing Personally Identifiable Information. 
        Secure, deterministic, and OMOP-ready.
      </p>
      <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
        <a 
          href="#how-it-works"
          className="px-8 py-4 bg-brand-teal text-white rounded-xl font-bold text-lg hover:shadow-lg hover:shadow-brand-teal/20 transition-all flex items-center gap-2 group"
        >
          See How It Works
          <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
        </a>
        <button className="px-8 py-4 bg-white border border-brand-gray/20 text-brand-dark rounded-xl font-bold text-lg hover:bg-brand-gray/5 transition-all">
          Read Documentation
        </button>
      </div>
    </motion.div>

    {/* Floating Elements */}
    <motion.div 
      animate={{ y: [0, -20, 0] }}
      transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
      className="absolute bottom-20 left-10 hidden lg:block"
    >
      <div className="p-4 bg-white rounded-2xl shadow-xl border border-brand-gray/10 flex items-center gap-4">
        <div className="w-10 h-10 bg-blue-500/10 rounded-full flex items-center justify-center">
          <Database className="text-blue-500 w-5 h-5" />
        </div>
        <div>
          <div className="text-[10px] font-bold text-brand-gray uppercase tracking-wider">Source Data</div>
          <div className="text-sm font-bold text-brand-dark">Hospital A</div>
        </div>
      </div>
    </motion.div>

    <motion.div 
      animate={{ y: [0, 20, 0] }}
      transition={{ duration: 5, repeat: Infinity, ease: "easeInOut", delay: 1 }}
      className="absolute top-40 right-10 hidden lg:block"
    >
      <div className="p-4 bg-white rounded-2xl shadow-xl border border-brand-gray/10 flex items-center gap-4">
        <div className="w-10 h-10 bg-brand-teal/10 rounded-full flex items-center justify-center">
          <Lock className="text-brand-teal w-5 h-5" />
        </div>
        <div>
          <div className="text-[10px] font-bold text-brand-gray uppercase tracking-wider">Security</div>
          <div className="text-sm font-bold text-brand-dark">Project Salt</div>
        </div>
      </div>
    </motion.div>
  </section>
);

const AnimationSection = () => {
  const containerRef = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start start", "end end"]
  });

  // Stage 1: Silos (0 - 0.2)
  const siloOpacity = useTransform(scrollYProgress, [0, 0.05, 0.15, 0.2], [0, 1, 1, 0]);
  const siloScale = useTransform(scrollYProgress, [0, 0.05], [0.8, 1]);

  // Stage 2: Tokenization (0.2 - 0.6)
  const tokenizationOpacity = useTransform(scrollYProgress, [0.15, 0.25, 0.55, 0.65], [0, 1, 1, 0]);
  
  // Flow animations for Hospital 1
  const h1_pii_x = useTransform(scrollYProgress, [0.25, 0.32], [-180, 220]);
  const h1_pii_opacity = useTransform(scrollYProgress, [0.25, 0.28, 0.32, 0.35], [0, 1, 1, 0]);
  const h1_token_x = useTransform(scrollYProgress, [0.32, 0.4], [-220, 150]);
  const h1_token_opacity = useTransform(scrollYProgress, [0.32, 0.36, 0.4, 0.44], [0, 1, 1, 0]);

  // Flow animations for Hospital 2
  const h2_pii_x = useTransform(scrollYProgress, [0.35, 0.42], [-180, 220]);
  const h2_pii_opacity = useTransform(scrollYProgress, [0.35, 0.38, 0.42, 0.45], [0, 1, 1, 0]);
  const h2_token_x = useTransform(scrollYProgress, [0.42, 0.5], [-220, 150]);
  const h2_token_opacity = useTransform(scrollYProgress, [0.42, 0.46, 0.5, 0.54], [0, 1, 1, 0]);

  // Flow animations for Hospital 3
  const h3_pii_x = useTransform(scrollYProgress, [0.45, 0.52], [-180, 220]);
  const h3_pii_opacity = useTransform(scrollYProgress, [0.45, 0.48, 0.52, 0.55], [0, 1, 1, 0]);
  const h3_token_x = useTransform(scrollYProgress, [0.52, 0.6], [-220, 150]);
  const h3_token_opacity = useTransform(scrollYProgress, [0.52, 0.56, 0.6, 0.64], [0, 1, 1, 0]);

  // Stage 3: Result (0.6 - 1)
  const resultOpacity = useTransform(scrollYProgress, [0.6, 0.7, 1], [0, 1, 1]);
  const connectionWidth = useTransform(scrollYProgress, [0.7, 0.8], ["0%", "100%"]);

  const sourceHospitalName = useTransform(scrollYProgress, (pos) => {
    if (pos < 0.35) return "Hospital A";
    if (pos < 0.45) return "Hospital B";
    return "Hospital C";
  });

  return (
    <section id="how-it-works" ref={containerRef} className="relative h-[400vh] bg-brand-dark">
      <div className="sticky top-0 h-screen w-full flex items-center justify-center overflow-hidden">
        
        {/* Stage 1: The Challenge */}
        <motion.div 
          style={{ opacity: siloOpacity, scale: siloScale }}
          className="absolute inset-0 flex flex-col items-center justify-center px-6"
        >
          <div className="text-center mb-16 max-w-2xl">
            <h2 className="text-3xl md:text-5xl font-bold text-white mb-6">The Challenge: Data Silos</h2>
            <p className="text-brand-gray text-lg">
              Patient data is trapped in disconnected systems. Sharing PII is a security risk, 
              but tracking journeys is essential for research.
            </p>
          </div>
          
          <div className="flex flex-wrap justify-center gap-12 relative">
            {[1, 2, 3].map((i) => (
              <div key={i} className="relative group">
                <div className="w-40 h-56 bg-white/5 border border-white/10 rounded-2xl backdrop-blur-sm flex flex-col items-center justify-center p-6 transition-all group-hover:border-brand-teal/50">
                  <Database className="w-12 h-12 text-brand-gray mb-4" />
                  <div className="text-white font-bold mb-2">Hospital {String.fromCharCode(64 + i)}</div>
                  <div className="space-y-2 w-full">
                    <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                      <div className="h-full w-3/4 bg-brand-gray/30" />
                    </div>
                    <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                      <div className="h-full w-1/2 bg-brand-gray/30" />
                    </div>
                  </div>
                  
                  {/* PII Record */}
                  <div className="absolute -bottom-4 left-1/2 -translate-x-1/2 w-32 bg-white rounded-lg shadow-xl p-2 text-[8px] font-mono text-brand-dark">
                    <div className="border-b border-gray-100 pb-1 mb-1 font-bold">PATIENT_RECORD</div>
                    <div>NAME: JANE DOE</div>
                    <div>DOB: 1985-04-12</div>
                    <div>GEN: FEMALE</div>
                  </div>
                </div>
                {/* Silo Barrier */}
                {i < 3 && (
                  <div className="absolute -right-8 top-1/2 -translate-y-1/2 w-4 h-32 bg-red-500/20 rounded-full blur-sm" />
                )}
              </div>
            ))}
            
            <motion.div 
              animate={{ y: [0, -10, 0] }}
              transition={{ duration: 2, repeat: Infinity }}
              className="absolute -top-12 left-1/2 -translate-x-1/2"
            >
              <div className="bg-white text-brand-dark px-4 py-2 rounded-full font-bold shadow-2xl flex items-center gap-2">
                <Info className="w-4 h-4 text-brand-teal" />
                <span>How can we link these?</span>
              </div>
            </motion.div>
          </div>
        </motion.div>

        {/* Stage 2: The Solution (Tokenization) */}
        <motion.div 
          style={{ opacity: tokenizationOpacity }}
          className="absolute inset-0 flex flex-col items-center justify-center px-6"
        >
          <div className="text-center mb-20">
            <h2 className="text-3xl md:text-5xl font-bold text-white mb-6">The OFT Protocol</h2>
            <p className="text-brand-gray text-lg max-w-2xl mx-auto">
              PII is transformed into a secure, deterministic token using a private "Project Salt".
            </p>
          </div>

          <div className="relative w-full max-w-5xl flex items-center justify-between">
            {/* Source Hospital */}
            <div className="w-64 h-80 bg-white/5 border border-white/10 rounded-3xl p-8 flex flex-col items-center justify-center">
              <Database className="w-16 h-16 text-brand-gray mb-6" />
              <motion.div className="text-white font-bold text-xl">
                {sourceHospitalName}
              </motion.div>
              <div className="mt-8 space-y-3 w-full">
                <div className="h-2 w-full bg-white/10 rounded-full" />
                <div className="h-2 w-2/3 bg-white/10 rounded-full" />
              </div>
            </div>

            {/* Tokenization Engine */}
            <div className="relative group">
              <div className="w-48 h-48 bg-brand-teal rounded-full flex items-center justify-center shadow-[0_0_50px_rgba(56,178,172,0.3)] relative z-10">
                <Fingerprint className="w-20 h-20 text-white" />
              </div>
              
              {/* Salt Input */}
              <motion.div 
                animate={{ y: [20, 0, 20] }}
                transition={{ duration: 3, repeat: Infinity }}
                className="absolute -top-24 left-1/2 -translate-x-1/2 flex flex-col items-center"
              >
                <div className="w-12 h-12 bg-white rounded-xl shadow-lg flex items-center justify-center mb-2">
                  <Lock className="text-brand-teal w-6 h-6" />
                </div>
                <div className="text-[10px] font-bold text-brand-teal uppercase tracking-widest">Project Salt</div>
              </motion.div>

              {/* Animated Rings */}
              <div className="absolute inset-0 -m-4 border-2 border-brand-teal/30 rounded-full animate-[ping_3s_linear_infinite]" />
              <div className="absolute inset-0 -m-8 border border-brand-teal/20 rounded-full animate-[ping_4s_linear_infinite]" />
            </div>

            {/* Resulting Table */}
            <div className="w-64 h-80 bg-white/5 border border-brand-teal/30 rounded-3xl p-8 flex flex-col items-center justify-center">
              <Layers className="w-16 h-16 text-brand-teal mb-6" />
              <div className="text-white font-bold text-xl">OMOP PERSON</div>
              <div className="mt-8 space-y-3 w-full">
                <div className="h-2 w-full bg-brand-teal/20 rounded-full" />
                <div className="h-2 w-full bg-brand-teal/20 rounded-full" />
              </div>
            </div>

            {/* Flowing Elements - Hospital 1 */}
            <motion.div 
              style={{ x: h1_pii_x, opacity: h1_pii_opacity }}
              className="absolute left-64 top-1/2 -translate-y-1/2 bg-white px-4 py-2 rounded-lg shadow-xl text-[10px] font-mono z-20"
            >
              <div className="text-brand-gray text-[8px] mb-1">HOSPITAL A: PII</div>
              JANE DOE, 1985-04-12...
            </motion.div>

            <motion.div 
              style={{ x: h1_token_x, opacity: h1_token_opacity }}
              className="absolute right-64 top-1/2 -translate-y-1/2 bg-brand-teal text-white px-4 py-2 rounded-lg shadow-xl text-[10px] font-mono z-20"
            >
              <div className="text-white/70 text-[8px] mb-1">HOSPITAL A: TOKEN</div>
              nuyWVj...AJ9+Sg=
            </motion.div>

            {/* Flowing Elements - Hospital 2 */}
            <motion.div 
              style={{ x: h2_pii_x, opacity: h2_pii_opacity }}
              className="absolute left-64 top-1/2 -translate-y-1/2 bg-white px-4 py-2 rounded-lg shadow-xl text-[10px] font-mono z-20"
            >
              <div className="text-brand-gray text-[8px] mb-1">HOSPITAL B: PII</div>
              JANE DOE, 1985-04-12...
            </motion.div>

            <motion.div 
              style={{ x: h2_token_x, opacity: h2_token_opacity }}
              className="absolute right-64 top-1/2 -translate-y-1/2 bg-brand-teal text-white px-4 py-2 rounded-lg shadow-xl text-[10px] font-mono z-20"
            >
              <div className="text-white/70 text-[8px] mb-1">HOSPITAL B: TOKEN</div>
              nuyWVj...AJ9+Sg=
            </motion.div>

            {/* Flowing Elements - Hospital 3 */}
            <motion.div 
              style={{ x: h3_pii_x, opacity: h3_pii_opacity }}
              className="absolute left-64 top-1/2 -translate-y-1/2 bg-white px-4 py-2 rounded-lg shadow-xl text-[10px] font-mono z-20"
            >
              <div className="text-brand-gray text-[8px] mb-1">HOSPITAL C: PII</div>
              JANE DOE, 1985-04-12...
            </motion.div>

            <motion.div 
              style={{ x: h3_token_x, opacity: h3_token_opacity }}
              className="absolute right-64 top-1/2 -translate-y-1/2 bg-brand-teal text-white px-4 py-2 rounded-lg shadow-xl text-[10px] font-mono z-20"
            >
              <div className="text-white/70 text-[8px] mb-1">HOSPITAL C: TOKEN</div>
              nuyWVj...AJ9+Sg=
            </motion.div>
          </div>
        </motion.div>

        {/* Stage 3: The Result */}
        <motion.div 
          style={{ opacity: resultOpacity }}
          className="absolute inset-0 flex flex-col items-center justify-center px-6"
        >
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-5xl font-bold text-white mb-6">Unified Patient Journey</h2>
            <p className="text-brand-gray text-lg max-w-2xl mx-auto">
              Identical tokens link records across institutions with zero PII shared.
            </p>
          </div>

          <div className="relative w-full max-w-5xl z-0">
            <div className="flex justify-between relative z-10">
              {[1, 2, 3].map((i) => (
                <div key={i} className="w-64 bg-[#002244] border border-brand-teal/20 rounded-2xl p-6 shadow-xl relative z-10">
                  <div className="flex items-center gap-3 mb-4">
                    <Database className="w-5 h-5 text-brand-gray" />
                    <span className="text-white font-bold text-sm">Hospital {String.fromCharCode(64 + i)}</span>
                  </div>
                  <div className="bg-brand-teal/10 border border-brand-teal/20 rounded-lg p-3">
                    <div className="text-[8px] text-brand-teal font-bold uppercase mb-1">person_source_value</div>
                    <div className="text-[10px] font-mono text-white truncate">nuyWVj...AJ9+Sg=</div>
                  </div>
                  <div className="mt-4 flex items-center gap-2 text-[10px] text-brand-gray">
                    <CheckCircle2 className="w-3 h-3 text-green-500" />
                    <span>PII Removed</span>
                  </div>
                </div>
              ))}
            </div>

            {/* Connection Line (Placed in z-0 to reside in the back) */}
            <div className="absolute top-1/2 left-0 w-full h-0.5 bg-brand-teal/20 -translate-y-1/2 z-0" />
            <motion.div 
              style={{ width: connectionWidth }}
              className="absolute top-1/2 left-0 h-0.5 bg-brand-teal shadow-[0_0_15px_rgba(0,122,255,0.8)] -translate-y-1/2 z-0"
            />
          </div>
          
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            className="mt-20 px-6 py-3 bg-green-500/10 border border-green-500/20 rounded-full text-green-400 font-bold flex items-center gap-2"
          >
            <CheckCircle2 className="w-5 h-5" />
            <span>Complete patient journey achieved with zero PII shared</span>
          </motion.div>
        </motion.div>

      </div>
    </section>
  );
};

const Benefits = () => {
  const benefits = [
    {
      title: "Privacy Preserving",
      description: "Personally Identifiable Information (PII) never leaves the hospital's secure environment.",
      icon: Shield,
      color: "text-blue-500",
      bg: "bg-blue-500/10"
    },
    {
      title: "Longitudinal Data",
      description: "Seamlessly track patient journeys and outcomes across multiple healthcare institutions.",
      icon: ArrowRight,
      color: "text-brand-teal",
      bg: "bg-brand-teal/10"
    },
    {
      title: "Deterministic",
      description: "The same patient input always generates the same secure token, ensuring reliable linkage.",
      icon: Zap,
      color: "text-amber-500",
      bg: "bg-amber-500/10"
    }
  ];

  return (
    <section id="benefits" className="py-32 px-6 bg-white">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-20">
          <h2 className="text-4xl font-extrabold text-brand-dark mb-4">Why OFT?</h2>
          <p className="text-brand-gray text-lg max-w-2xl mx-auto">
            A robust protocol designed for the modern healthcare data landscape.
          </p>
        </div>
        
        <div className="grid md:grid-cols-3 gap-8">
          {benefits.map((benefit, i) => (
            <motion.div 
              key={i}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.1 }}
              className="p-8 rounded-3xl border border-brand-gray/10 hover:border-brand-teal/30 hover:shadow-xl hover:shadow-brand-teal/5 transition-all group"
            >
              <div className={`w-14 h-14 ${benefit.bg} rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform`}>
                <benefit.icon className={`w-7 h-7 ${benefit.color}`} />
              </div>
              <h3 className="text-xl font-bold text-brand-dark mb-4">{benefit.title}</h3>
              <p className="text-brand-gray leading-relaxed">
                {benefit.description}
              </p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};

const CodeSnippet = () => {
  const code = `from oft.pandas import tokenize

# Define your PII columns
pii_columns = ['first_name', 'last_name', 'birth_date', 'gender']

# Your secret project salt
salt = "my-secure-project-salt"

# Generate secure tokens
df['person_source_value'] = tokenize(
    df[pii_columns], 
    salt=salt
)

# PII can now be safely dropped
df.drop(columns=pii_columns, inplace=True)`;

  return (
    <section id="code" className="py-32 px-6 bg-brand-dark text-white overflow-hidden">
      <div className="max-w-7xl mx-auto grid lg:grid-cols-2 gap-16 items-center">
        <div>
          <h2 className="text-4xl font-extrabold mb-6">Simple Integration</h2>
          <p className="text-brand-gray text-lg mb-8 leading-relaxed">
            Integrating OMOP Federated Token into your existing data pipeline is straightforward. 
            Our Python library handles the heavy lifting of secure hashing and salting.
          </p>
          <ul className="space-y-4">
            {[
              "Native Pandas & Spark support",
              "Deterministic hashing (SHA-256)",
              "Customizable salting per project",
              "OMOP CDM Compatible"
            ].map((item, i) => (
              <li key={i} className="flex items-center gap-3">
                <div className="w-5 h-5 bg-brand-teal/20 rounded-full flex items-center justify-center">
                  <CheckCircle2 className="w-3 h-3 text-brand-teal" />
                </div>
                <span className="text-brand-gray font-medium">{item}</span>
              </li>
            ))}
          </ul>
        </div>
        
        <motion.div 
          initial={{ opacity: 0, x: 50 }}
          whileInView={{ opacity: 1, x: 0 }}
          viewport={{ once: true }}
          className="relative"
        >
          <div className="absolute -inset-4 bg-brand-teal/20 blur-3xl rounded-full" />
          <div className="relative bg-[#0D1117] rounded-2xl border border-white/10 shadow-2xl overflow-hidden">
            <div className="flex items-center gap-2 px-4 py-3 bg-white/5 border-b border-white/10">
              <div className="w-3 h-3 rounded-full bg-red-500/50" />
              <div className="w-3 h-3 rounded-full bg-amber-500/50" />
              <div className="w-3 h-3 rounded-full bg-green-500/50" />
              <span className="ml-2 text-xs font-mono text-brand-gray">tokenization.py</span>
            </div>
            <pre className="p-6 text-sm font-mono overflow-x-auto leading-relaxed">
              <code className="text-brand-gray">
                {code.split('\n').map((line, i) => {
                  if (line.startsWith('#')) return <div key={i} className="text-green-500/70">{line}</div>;
                  if (line.includes('import') || line.includes('from')) return <div key={i} className="text-pink-400">{line}</div>;
                  return <div key={i}>{line}</div>;
                })}
              </code>
            </pre>
          </div>
        </motion.div>
      </div>
    </section>
  );
};

const Footer = () => (
  <footer className="py-12 px-6 border-top border-brand-gray/10 bg-white">
    <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-8">
      <div className="flex items-center gap-2">
        <div className="w-6 h-6 bg-brand-teal rounded flex items-center justify-center">
          <Fingerprint className="text-white w-4 h-4" />
        </div>
        <span className="font-bold text-brand-dark">OMOP Federated Token (OFT)</span>
      </div>
      
      <div className="flex items-center gap-8 text-sm text-brand-gray">
        <a href="https://iomed.health" target="_blank" rel="noopener noreferrer" className="hover:text-brand-teal transition-colors flex items-center gap-1">
          iomed.health
          <ExternalLink className="w-3 h-3" />
        </a>
        <a href="#" className="hover:text-brand-teal transition-colors">Documentation</a>
        <a href="#" className="hover:text-brand-teal transition-colors">Privacy Policy</a>
      </div>
      
      <div className="flex items-center gap-4">
        <a href="https://github.com/iomedhealth/oft" target="_blank" rel="noopener noreferrer" className="p-2 text-brand-gray hover:text-brand-dark transition-colors">
          <Github className="w-5 h-5" />
        </a>
        <a href="#" className="p-2 text-brand-gray hover:text-brand-dark transition-colors">
          <ExternalLink className="w-5 h-5" />
        </a>
      </div>
    </div>
    <div className="max-w-7xl mx-auto mt-12 pt-8 border-t border-brand-gray/10 text-center text-xs text-brand-gray">
      © {new Date().getFullYear()} OMOP Federated Token (OFT) Protocol. Built for secure healthcare research.
    </div>
  </footer>
);

export default function App() {
  return (
    <div className="min-h-screen font-sans selection:bg-brand-teal selection:text-white">
      <Navbar />
      <Hero />
      <AnimationSection />
      <Benefits />
      <CodeSnippet />
      <Footer />
    </div>
  );
}
