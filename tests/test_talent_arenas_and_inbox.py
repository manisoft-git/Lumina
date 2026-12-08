#!/usr/bin/env python3
"""Tests for the 12 Talent Arenas and WhatsApp Unread Badge Clearing Mechanics"""
import unittest
import sys
import os
import uuid

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import create_app
from models import User, init_db, db_execute, db_fetchone, db_fetchall

class TestTalentArenasAndInbox(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.app.config['WTF_CSRF_ENABLED'] = False
        cls.client = cls.app.test_client()
        with cls.app.app_context():
            init_db()

    def setUp(self):
        # Create unique student user for testing
        with self.app.app_context():
            rand = uuid.uuid4().hex[:6]
            uname = f'arena_user_{rand}'
            self.uid = User.create(uname, f'Student {rand}', f'{uname}@school.edu', 'pass123', role='student')
            
            p_uname = f'parent_{rand}'
            self.pid = User.create(p_uname, f'Parent {rand}', f'{p_uname}@school.edu', 'pass123', role='parent')

    def test_briefing_navbar_button(self):
        """Verify navbar and command palette use 'Briefing' instead of 'Principal Briefing'."""
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn('🎓 Briefing', html)
        self.assertNotIn('🎓 Principal Briefing', html)
        self.assertNotIn('Principal Briefing & Laptop Grant Proposal', html)
        self.assertIn('Briefing & Laptop Grant Proposal', html)

    def test_games_hub_twenty_one_domains(self):
        """Verify Games Hub displays all 21 domains including Drawing Studio, NeuroFocus, LogicGate, CipherQuest, Spatial 3D, ChronoLogix, NeuroBeat."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)
        resp = self.client.get('/games')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn('21 standardized cognitive &amp; academic domains', html)
        self.assertIn('/olympiad', html)
        self.assertIn('/code_sprint', html)
        self.assertIn('/spelling_bee', html)
        self.assertIn('/sudoku', html)
        self.assertIn('/geo_quest', html)
        self.assertIn('/grammar_scalpel', html)
        self.assertIn('/spatial_rotation', html)
        self.assertIn('/chronologix', html)
        self.assertIn('/neurobeat', html)
        self.assertIn('/drawing', html)
        self.assertIn('/neurofocus', html)
        self.assertIn('/logic_gate', html)
        self.assertIn('/cipher_quest', html)
        self.assertIn('/daily_triad', html)
        self.assertIn('/battle_royale', html)

    def test_olympiad_arena_and_submit(self):
        """Verify Cowbellpedia STEM Olympiad arena loads and records score/XP."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/olympiad')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'STEM Olympiad', resp.data)

        # Submit
        sub_resp = self.client.post('/api/olympiad/submit', json={
            'score': 8,
            'total': 10
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('score'), 8)
        self.assertGreater(data.get('xp_earned', 0), 0)

    def test_code_sprint_arena_and_submit(self):
        """Verify Algorithmic Logic & Code Debugger arena loads and records score/XP."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/code_sprint')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Code Debugger', resp.data)

        # Submit
        sub_resp = self.client.post('/api/code_sprint/submit', json={
            'score': 6
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('score'), 6)
        self.assertGreater(data.get('xp_earned', 0), 0)

    def test_spelling_bee_arena_and_submit(self):
        """Verify Oratory Spelling Bee arena loads and records score/XP."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/spelling_bee')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Spelling Bee', resp.data)

        # Submit
        sub_resp = self.client.post('/api/spelling_bee/submit', json={
            'score': 7
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('score'), 7)
        self.assertGreater(data.get('xp_earned', 0), 0)

    def test_sudoku_arena_and_submit(self):
        """Verify Deductive Sudoku Grid arena loads and records score/XP."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/sudoku')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Sudoku Grid', resp.data)

        # Submit
        sub_resp = self.client.post('/api/sudoku/submit', json={
            'grid_size': 4,
            'time_sec': 30
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertGreater(data.get('xp_earned', 0), 0)

    def test_geo_quest_arena_and_submit(self):
        """Verify African & Global GeoQuest arena loads and records score/XP."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/geo_quest')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'GeoQuest', resp.data)

        # Submit GeoQuest score
        sub_resp = self.client.post('/api/geo_quest/submit', json={
            'score': 12,
            'total': 15
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('score'), 12)
        self.assertGreater(data.get('xp_earned', 0), 0)

    def test_grammar_scalpel_arena_and_submit(self):
        """Verify English Grammar & Syntax Scalpel arena loads and records score/XP."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/grammar_scalpel')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Grammar', resp.data)

        # Submit Grammar Scalpel score
        sub_resp = self.client.post('/api/grammar_scalpel/submit', json={
            'score': 14,
            'total': 15
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('score'), 14)
        self.assertGreater(data.get('xp_earned', 0), 0)

    def test_whatsapp_unread_cleared_on_reply(self):
        """Verify that answering a WhatsApp message clears unread signs completely."""
        cid = f'direct_{min(self.uid, self.pid)}_{max(self.uid, self.pid)}'
        
        # Parent sends a message to student
        with self.app.app_context():
            db_execute(
                'INSERT INTO direct_messages (conversation_id, sender_id, receiver_id, sender_alias, is_anonymous, message) VALUES (?, ?, ?, ?, ?, ?)',
                (cid, self.pid, self.uid, 'Parent', 0, 'Are you prepared for the Olympiad?')
            )

        # Student logs in
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        # 1. Thread list must report 1 unread message
        threads = self.client.get('/api/messages/conversations').get_json()
        thread = next((t for t in threads if t['id'] == cid), None)
        self.assertIsNotNone(thread)
        self.assertEqual(thread['unread_count'], 1)

        # 2. Student replies / answers the message
        reply_resp = self.client.post('/api/messages/send', json={
            'conversation_id': cid,
            'receiver_id': self.pid,
            'message': 'Yes! I scored 8/10 in the Cowbellpedia Olympiad!'
        })
        self.assertEqual(reply_resp.status_code, 200)

        # 3. Thread list unread count must now be 0 since student answered
        threads_after = self.client.get('/api/messages/conversations').get_json()
        thread_after = next((t for t in threads_after if t['id'] == cid), None)
        self.assertIsNotNone(thread_after)
        self.assertEqual(thread_after['unread_count'], 0, 'Unread count should be 0 after replying')

        # 4. In database, incoming message must have read_at set
        with self.app.app_context():
            row = db_fetchone('SELECT read_at FROM direct_messages WHERE conversation_id=? AND receiver_id=?', (cid, self.uid))
            self.assertIsNotNone(row[0], 'Incoming message read_at must be populated after answer')

    def test_whatsapp_mark_read_endpoint(self):
        """Verify explicit /api/messages/mark_read clears unread count."""
        cid = f'direct_{min(self.uid, self.pid)}_{max(self.uid, self.pid)}'
        with self.app.app_context():
            db_execute(
                'INSERT INTO direct_messages (conversation_id, sender_id, receiver_id, sender_alias, is_anonymous, message) VALUES (?, ?, ?, ?, ?, ?)',
                (cid, self.pid, self.uid, 'Parent', 0, 'Great job!')
            )

        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        # Call mark_read
        resp = self.client.post('/api/messages/mark_read', json={'conversation_id': cid})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json().get('unread_count'), 0)

    def test_inter_house_standings_aggregation(self):
        """Verify get_inter_house_standings aggregates all 4 Good Shepherd houses."""
        from models import get_inter_house_standings
        with self.app.app_context():
            standings = get_inter_house_standings()
            self.assertEqual(len(standings), 4)
            names = [h['name'] for h in standings]
            self.assertIn('St. Michael House', names)
            self.assertIn('St. Gabriel House', names)
            self.assertIn('St. Raphael House', names)
            self.assertIn('St. Joseph House', names)
            for h in standings:
                self.assertIn('points', h)
                self.assertIn('members', h)
                self.assertIn('color', h)

    def test_certificates_distinction_page(self):
        """Verify certificates page loads with Good Shepherd distinction diploma."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/certificates')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn('Good Shepherd Catholic College', html)
        self.assertIn('Certificate of Academic Distinction', html)
        self.assertIn('GeoQuest', html)
        self.assertIn('Grammar Scalpel', html)

    def test_principal_briefing_inter_house_and_twenty_one_arenas(self):
        """Verify Principal Briefing presents 21 arenas and Good Shepherd House Championship."""
        with self.client.session_transaction() as sess:
            sess['principal_unlocked'] = True

        resp = self.client.get('/principal')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn('21 Arenas', html)
        self.assertIn('Inter-House Cognitive & Academic Championship', html)
        self.assertIn('St. Michael House', html)

    def test_spatial_rotation_arena_and_submit(self):
        """Verify Arena 15 Spatial 3D Mental Rotation loads and submits score."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/spatial_rotation')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Spatial 3D Mental Rotation', resp.data)

        sub_resp = self.client.post('/api/spatial_rotation/submit', json={
            'score': 9,
            'total': 10
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('tier'), 'legendary')

    def test_chronologix_arena_and_submit(self):
        """Verify Arena 16 ChronoLogix Timeline loads and submits score."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/chronologix')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'ChronoLogix Timeline Arena', resp.data)

        sub_resp = self.client.post('/api/chronologix/submit', json={
            'score': 8,
            'total': 8
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('tier'), 'legendary')

    def test_daily_triad_and_submit(self):
        """Verify Daily Cognitive Triad loads today questions and completes circuit."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/daily_triad')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Daily Cognitive Triad', resp.data)

        # Get questions
        q_resp = self.client.get('/api/daily_triad/today')
        self.assertEqual(q_resp.status_code, 200)
        q_data = q_resp.get_json()
        self.assertEqual(len(q_data.get('questions', [])), 3)

        # Complete
        comp_resp = self.client.post('/api/daily_triad/complete', json={
            'score': 3,
            'total': 3
        })
        self.assertEqual(comp_resp.status_code, 200)
        c_data = comp_resp.get_json()
        self.assertEqual(c_data.get('status'), 'ok')
        self.assertGreaterEqual(c_data.get('streak', 0), 1)

    def test_battle_royale_routes(self):
        """Verify Classroom Battle Royale host and play views load."""
        h_resp = self.client.get('/battle_royale/host')
        self.assertEqual(h_resp.status_code, 200)
        self.assertIn(b'Classroom Battle Royale', h_resp.data)

        p_resp = self.client.get('/battle_royale/play')
        self.assertEqual(p_resp.status_code, 200)
        self.assertIn(b'Join Battle Royale', p_resp.data)

    def test_procedural_apis(self):
        """Verify procedural question APIs synthesize infinite non-repeating questions."""
        math_resp = self.client.get('/api/procedural/math?count=3&tier=2')
        self.assertEqual(math_resp.status_code, 200)
        m_data = math_resp.get_json()
        self.assertEqual(len(m_data.get('questions', [])), 3)

        code_resp = self.client.get('/api/procedural/code?count=3&tier=1')
        self.assertEqual(code_resp.status_code, 200)
        c_data = code_resp.get_json()
        self.assertEqual(len(c_data.get('questions', [])), 3)

        pat_resp = self.client.get('/api/procedural/pattern?count=3&tier=1')
        self.assertEqual(pat_resp.status_code, 200)
        p_data = pat_resp.get_json()
        self.assertEqual(len(p_data.get('questions', [])), 3)

    def test_pwa_manifest_and_sw(self):
        """Verify PWA manifest and service worker are served with valid headers."""
        m_resp = self.client.get('/manifest.json')
        self.assertEqual(m_resp.status_code, 200)
        self.assertIn('Lumina', m_resp.data.decode('utf-8'))

        sw_resp = self.client.get('/sw.js')
        self.assertEqual(sw_resp.status_code, 200)
        self.assertIn(b'CACHE_NAME', sw_resp.data)

    def test_neurobeat_arena_and_submit(self):
        """Verify Arena 17 NeuroBeat Auditory Span loads and submits score."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/neurobeat')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'NeuroBeat Auditory Span', resp.data)

        sub_resp = self.client.post('/api/neurobeat/submit', json={
            'max_span': 7,
            'rounds_cleared': 5
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('max_span'), 7)
        self.assertEqual(data.get('tier'), 'gold')
        self.assertIsNotNone(data.get('history_id'))

    def test_arena_cohort_leaderboard(self):
        """Verify cohort leaderboard returns top scores for an arena."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        self.client.post('/api/geo_quest/submit', json={'score': 9, 'total': 10})

        resp = self.client.get('/api/arena/geo_quest/leaderboard')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('arena'), 'geo_quest')
        self.assertIsInstance(data.get('leaders'), list)
        self.assertGreaterEqual(len(data.get('leaders')), 1)

    def test_drawing_cognitive_area_artwork_and_showcase(self):
        """Verify Arena 18 NeuroCanvas loads, saves PNG artwork, serves artwork PNG, and publishes visual art to Showcase."""
        import base64
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        resp = self.client.get('/drawing')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'NeuroCanvas Cognitive Drawing Area', resp.data)

        # Minimal valid 1x1 PNG data URI
        tiny_png = base64.b64encode(
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde'
            b'\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x03\x01\x01\x00\xc9\xfe\x92\xef\x00\x00\x00\x00IEND\xaeB`\x82'
        ).decode('ascii')
        sub_resp = self.client.post('/api/drawing/submit', json={
            'mode': 'trace',
            'title': 'Golden Mandala Calibration',
            'score': 92,
            'accuracy': 93.4,
            'coverage': 91.0,
            'steadiness': 89.5,
            'duration_ms': 14200,
            'image_data': f'data:image/png;base64,{tiny_png}'
        })
        self.assertEqual(sub_resp.status_code, 200)
        data = sub_resp.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('score'), 92)
        self.assertEqual(data.get('tier'), 'legendary')
        self.assertTrue(data.get('artwork_url', '').startswith('/api/drawing/artwork/'))

        # Verify artwork PNG serves cleanly
        art_resp = self.client.get(data['artwork_url'])
        self.assertEqual(art_resp.status_code, 200)
        self.assertEqual(art_resp.mimetype, 'image/png')
        self.assertTrue(art_resp.data.startswith(b'\x89PNG'))

        # Publish to Showcase and verify visual_art filter
        pub_resp = self.client.post('/showcase/post', json={
            'history_id': data['history_id'],
            'content': 'Trace precision artwork!'
        })
        self.assertEqual(pub_resp.status_code, 200)
        self.assertTrue(pub_resp.get_json().get('success'))

        feed_resp = self.client.get('/showcase?filter=visual_art')
        self.assertEqual(feed_resp.status_code, 200)
        self.assertIn(b'Golden Mandala Calibration', feed_resp.data)

    def test_neurofocus_logic_gate_and_cipher_quest(self):
        """Verify Arenas 19-21 (NeuroFocus, LogicGate, CipherQuest) and new procedural APIs."""
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        # Arena 19: NeuroFocus
        nf_page = self.client.get('/neurofocus')
        self.assertEqual(nf_page.status_code, 200)
        self.assertIn(b'NeuroFocus Executive Attention', nf_page.data)
        nf_sub = self.client.post('/api/neurofocus/submit', json={'score': 11, 'total': 12, 'avg_ms': 620})
        self.assertEqual(nf_sub.status_code, 200)
        self.assertEqual(nf_sub.get_json().get('tier'), 'legendary')

        # Arena 20: LogicGate
        lg_page = self.client.get('/logic_gate')
        self.assertEqual(lg_page.status_code, 200)
        self.assertIn(b'LogicGate Boolean Circuit Lab', lg_page.data)
        lg_sub = self.client.post('/api/logic_gate/submit', json={'score': 8, 'total': 8})
        self.assertEqual(lg_sub.status_code, 200)
        self.assertEqual(lg_sub.get_json().get('tier'), 'legendary')

        # Arena 21: CipherQuest
        cq_page = self.client.get('/cipher_quest')
        self.assertEqual(cq_page.status_code, 200)
        self.assertIn(b'CipherQuest Cryptanalysis', cq_page.data)
        cq_sub = self.client.post('/api/cipher_quest/submit', json={'score': 7, 'total': 8})
        self.assertEqual(cq_sub.status_code, 200)
        self.assertEqual(cq_sub.get_json().get('tier'), 'legendary')

        # Procedural Logic & Cipher APIs
        l_proc = self.client.get('/api/procedural/logic?count=3&tier=2')
        self.assertEqual(l_proc.status_code, 200)
        self.assertEqual(len(l_proc.get_json().get('questions', [])), 3)

        c_proc = self.client.get('/api/procedural/cipher?count=4&tier=1')
        self.assertEqual(c_proc.status_code, 200)
        self.assertEqual(len(c_proc.get_json().get('questions', [])), 4)

    def test_pwa_icons_and_unified_audio_assets(self):
        """Verify generated PWA icons, clean analytics page, and unified sound.js assets."""
        for path in ['/static/icon.png', '/static/icon-192.png', '/static/icon-512.png', '/static/og-image.png']:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, f'Missing asset {path}')
            self.assertTrue(r.data.startswith(b'\x89PNG'))

        s_resp = self.client.get('/static/sound.js')
        self.assertEqual(s_resp.status_code, 200)
        self.assertNotIn(b'const LuminaAudio', s_resp.data)
        self.assertIn(b'window.LuminaAudio', s_resp.data)

        an_resp = self.client.get('/analytics')
        self.assertEqual(an_resp.status_code, 200)
        self.assertIn(b'Specialized Multi-Talent Spectrum', an_resp.data)
        self.assertNotIn(b'onclick="quickShareShowcase("', an_resp.data)

    def test_download_lumina_apk_endpoint(self):
        """Verify /download/Lumina.apk and /download/apk serve the signed Android APK package."""
        for route in ['/download/Lumina.apk', '/download/apk']:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.mimetype, 'application/vnd.android.package-archive')
            self.assertTrue(resp.data.startswith(b'PK'))
            resp.close()

        home_resp = self.client.get('/')
        self.assertEqual(home_resp.status_code, 200)
        self.assertIn(b'/download/Lumina.apk', home_resp.data)
        self.assertIn(b'openLuminaAppModal', home_resp.data)

    def test_offline_studio_and_cross_origin_sync(self):
        """Verify /offline-studio works publicly without login, matches Android asset, and /api/offline/sync records & deduplicates XP."""
        # Public access without login
        pub_client = self.app.test_client()
        off_resp = pub_client.get('/offline-studio')
        self.assertEqual(off_resp.status_code, 200)
        self.assertIn(b'NeuroCanvas Offline Studio', off_resp.data)
        self.assertIn(b'Offline Math Sprint', off_resp.data)
        self.assertIn(b'appendOfflineSyncEvent', off_resp.data)

        # Verify Android asset matches static/offline_studio.html
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        static_off = open(os.path.join(base_dir, 'static', 'offline_studio.html'), 'rb').read()
        apk_off = open(os.path.join(base_dir, 'android', 'app', 'src', 'main', 'assets', 'offline', 'index.html'), 'rb').read()
        self.assertEqual(static_off, apk_off)

        # Verify sw.js references /offline-studio fallback
        sw_resp = pub_client.get('/sw.js')
        self.assertEqual(sw_resp.status_code, 200)
        self.assertIn(b'/offline-studio', sw_resp.data)

        # Verify /api/offline/sync requires auth and deduplicates
        with self.client.session_transaction() as sess:
            sess['_user_id'] = str(self.uid)

        payload = {
            'events': [
                {
                    'arena_type': 'drawing',
                    'title': 'Offline NeuroCanvas Trace: 88%',
                    'metric_value': '88/100',
                    'score': 88,
                    'xp_delta': 88,
                    'played_at': '2026-12-08T11:45:00.000Z'
                },
                {
                    'arena_type': 'math',
                    'title': 'Offline Math Sprint: 45 Pts',
                    'metric_value': '45 Pts',
                    'score': 45,
                    'xp_delta': 90,
                    'played_at': '2026-12-08T11:46:00.000Z'
                }
            ]
        }
        sync1 = self.client.post('/api/offline/sync', json=payload).get_json()
        self.assertEqual(sync1.get('status'), 'ok')
        self.assertEqual(sync1.get('synced_count'), 2)
        self.assertEqual(sync1.get('total_xp_awarded'), 178)

        # Re-posting same events must be idempotent (0 duplicate XP)
        sync2 = self.client.post('/api/offline/sync', json=payload).get_json()
        self.assertEqual(sync2.get('status'), 'ok')
        self.assertEqual(sync2.get('synced_count'), 0)
        self.assertEqual(sync2.get('total_xp_awarded'), 0)


