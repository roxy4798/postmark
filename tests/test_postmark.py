import sys, unittest
from datetime import date
sys.path.insert(0,"app")
from engine import Postmark, seed
from connector import Gateway
import io, json

class T(unittest.TestCase):
    def setUp(self): self.p=seed(date(2026,12,30))
    def test_board_exact(self):
        b=self.p.board(); self.assertEqual(b["letters"],6); self.assertEqual(len(b["overdue"]),2)
        self.assertEqual(len(b["due_soon"]),2); self.assertEqual(len(b["waiting"]),2); self.assertEqual(b["quarantined"],1); self.assertTrue(b["log_ok"])
    def test_overdue_names(self):
        self.assertEqual([x["sender"] for x in self.p.board()["overdue"]],["Sam","Maya"])
    def test_draft_cites_exact(self):
        d=self.p.draft_reply("PM-001")["draft"]; self.assertIn("signed contract by 2026-12-28",d); self.assertIn("blue folder",d)
    def test_quarantine_no_draft(self):
        self.assertIsNone(self.p.draft_reply("PM-005")["draft"])
    def test_duplicate(self):
        r=self.p.receive("Maya","Dear friend, I will send you the signed contract by 2026-12-28. Did the blue folder arrive?")
        self.assertTrue(r["duplicate"]); self.assertEqual(len(self.p.letters),6)
    def test_forget_sentence_only(self):
        r=self.p.forget("Lantern Street"); self.assertEqual(r["removed_sentences"],1)
        sam=[l for l in self.p.letters if l["sender"]=="Sam"][0]
        self.assertNotIn("Lantern",sam["body"]); self.assertIn("roof repair",sam["body"])
    def test_secret_redacted(self):
        l=self.p.receive("Eve","My key is sk-1234567890abcdef please keep it.")
        self.assertNotIn("sk-1234",l["body"]); self.assertIn("[redacted]",l["body"])
    def test_invalid_date_ignored(self):
        l=self.p.receive("Eve","I will finish it by 2026-99-99.")
        self.assertIsNone(l["promises"][0]["due"])
    def test_empty_rejected(self):
        with self.assertRaises(ValueError): self.p.receive("","hello")
    def test_simulate_no_save(self):
        r=self.p.simulate("Alex","I will call tomorrow."); self.assertEqual(r["saved_letters"],6); self.assertEqual(len(self.p.letters),6)
    def test_undo_checkpoint(self):
        self.p.receive("Alex","Hello there."); self.assertEqual(len(self.p.letters),7)
        self.p.undo(); self.assertEqual(len(self.p.letters),6)
    def test_tamper_log(self):
        self.p.log[0]["payload"]["id"]="PM-999"; self.assertFalse(self.p.verify_log())
    def test_connector_no_auth(self):
        seen={}
        class R:
            status=200
            def read(self): return b'{"ok":true}'
            def __enter__(self): return self
            def __exit__(self,*a): pass
        def opener(req,timeout=0):
            seen["headers"]=dict(req.header_items()); seen["url"]=req.full_url; return R()
        g=Gateway("http://sprite.internal/v1/gateway/github/conn_x",opener=opener)
        out=g.post_reply("me/repo",7,"Dear Maya")
        self.assertTrue(out["connected"]); self.assertNotIn("Authorization",seen["headers"])
        self.assertIn("/repos/me/repo/issues/7/comments",seen["url"])
    def test_connector_honest_local(self):
        self.assertFalse(Gateway("").proof()["connected"])
    def test_relative_dates(self):
        l=self.p.receive("Alex","I will call tomorrow. We will ship in 3 days.")
        self.assertEqual([x["due"] for x in l["promises"]],["2026-12-31","2027-01-02"])
if __name__=="__main__": unittest.main()

class T2(unittest.TestCase):
    def setUp(self): self.p=seed(date(2026,12,30))
    def test_mark_answered_leaves_waiting(self):
        self.assertEqual(len(self.p.board()["waiting"]),2)
        self.p.mark_answered("PM-001")
        w=self.p.board()["waiting"]; self.assertEqual(len(w),1); self.assertEqual(w[0]["sender"],"Sam")
    def test_mark_answered_unknown(self):
        with self.assertRaises(KeyError): self.p.mark_answered("PM-999")
    def test_board_index_and_quarantine(self):
        b=self.p.board(); self.assertEqual(len(b["index"]),6)
        self.assertEqual(b["quarantined_letters"][0]["id"],"PM-005")
        self.assertEqual(b["keepsakes"],["PM-004"])
    def test_undo_after_receive_auto_checkpoint(self):
        self.p.receive("Alex","Hello there."); self.assertEqual(len(self.p.letters),7)
        self.p.undo(); self.assertEqual(len(self.p.letters),6)
    def test_undo_after_forget_restores_sentence(self):
        self.p.forget("Lantern Street")
        sam=[l for l in self.p.letters if l["sender"]=="Sam"][0]
        self.assertNotIn("Lantern",sam["body"])
        self.p.undo()
        sam=[l for l in self.p.letters if l["sender"]=="Sam"][0]
        self.assertIn("Lantern",sam["body"])
    def test_forget_blank_rejected(self):
        with self.assertRaises(ValueError): self.p.forget("   ")
    def test_persistence_roundtrip(self):
        import os, tempfile
        from engine import Postmark
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"state.json")
            os.environ["POSTMARK_STATE"]=path
            try:
                p=Postmark(); p.receive("Maya","I will send it tomorrow. Did it arrive?")
                q=Postmark(); self.assertTrue(q.load())
                self.assertEqual(len(q.letters),1); self.assertTrue(q.verify_log())
                self.assertEqual(q.board()["due_soon"][0]["sender"],"Maya")
            finally:
                del os.environ["POSTMARK_STATE"]


class T3(unittest.TestCase):
    def setUp(self): self.p=seed(date(2026,12,30))
    def test_seed_relative_any_day(self):
        p=seed(date(2027,1,6)); b=p.board()
        self.assertEqual((len(b["overdue"]),len(b["due_soon"]),len(b["waiting"]),b["quarantined"]),(2,2,2,1))
    def test_negation_not_promise(self):
        l=self.p.receive("Alex","I will not send the photos tomorrow.")
        self.assertEqual(l["promises"],[])
    def test_month_name_due(self):
        l=self.p.receive("Alex","I will deliver the keys by Jan 5.")
        self.assertEqual(l["promises"][0]["due"],"2027-01-05")
    def test_more_secrets_redacted(self):
        l=self.p.receive("Eve","token github_pat_1234567890abcdef and Bearer abcdefghijklmnop")
        self.assertNotIn("github_pat_1234",l["body"]); self.assertNotIn("abcdefghijklmnop",l["body"])
    def test_log_kind_tamper_detected(self):
        self.p.log[0]["kind"]="forged"; self.assertFalse(self.p.verify_log())
    def test_connector_repo_validation(self):
        g=Gateway("http://sprite.internal/v1/gateway/github/conn_x")
        with self.assertRaises(ValueError): g.list_issues("../etc/passwd")
        with self.assertRaises(ValueError): g.post_reply("me/repo","7;drop","x")
    def test_connector_proof_real_call(self):
        seen={}
        class R:
            status=200
            def read(self): return b'[{"number":1,"title":"Hi","body":"I will pay tomorrow.","user":{"login":"maya"}}]'
            def __enter__(self): return self
            def __exit__(self,*a): pass
        def opener(req,timeout=0):
            seen["headers"]=dict(req.header_items()); seen["url"]=req.full_url; return R()
        g=Gateway("http://sprite.internal/v1/gateway/github/conn_x",opener=opener)
        out=g.proof("me/repo")
        self.assertTrue(out["connected"]); self.assertEqual(out["open_issues_seen"],1)
        self.assertNotIn("Authorization",seen["headers"])
        out2=Gateway("http://sprite.internal/v1/gateway/github/conn_x",opener=opener).proof()
        self.assertFalse(out2["connected"]); self.assertTrue(out2["configured"])

class T4(unittest.TestCase):
    def setUp(self): self.p=seed(date(2026,12,30))
    def test_board_days_left_exact(self):
        b=self.p.board()
        self.assertEqual([x["days_left"] for x in b["overdue"]],[-3,-2])
        self.assertEqual([x["days_left"] for x in b["due_soon"]],[0,5])
    def test_draft_signed_duepost(self):
        self.assertIn("Duepost",self.p.draft_reply("PM-001")["draft"])
    def test_motion_frames_deterministic(self):
        import importlib.util, hashlib
        spec=importlib.util.spec_from_file_location("rf","scripts/render_frames.py")
        rf=importlib.util.module_from_spec(spec); spec.loader.exec_module(rf)
        a=[rf.frame_svg(n,19) for n in range(19)]
        self.assertEqual(a,[rf.frame_svg(n,19) for n in range(19)])
        self.assertEqual(rf.at(0),(-7.0,1.55,0.0))
        self.assertEqual(rf.at(1),(-4.3,1.0,1.0))
        self.assertNotEqual(a[0],a[-1])
