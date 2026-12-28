import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from test_build_review_page import BUILDER, valid_data, png_1x1

sys.path.insert(0, str(BUILDER.parent))
import build_review_page as builder


class ReviewGate(unittest.TestCase):
    def test_rejects_routine_pairing_placeholder_and_internal(self):
        for patch in (dict(question="请标出每款的款号"), dict(sourceName="行业知识库清单模板.docx"),
                      dict(question="图中对应哪款"), dict(question="请核实", needsEvidence=True)):
            data = valid_data("x.png")
            data["issues"][0].update(evidence=[{"excerpt": "样本"}], **patch)
            with self.assertRaises(ValueError):
                builder.customer_checks(data, True)
        data = valid_data("x.png")
        data["issues"][0]["evidence"] = [{"excerpt": "请对照原件确认对应条目"}]
        with self.assertRaises(ValueError):
            builder.customer_checks(data)
        data["issues"][0].update(question="请提供允许公开使用的脱敏病例图", evidence=[{"excerpt": "第七页，图二"}])
        builder.customer_checks(data, True)

    def test_preview_review_and_stale_rejection(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root)
            (p / "x.png").write_bytes(png_1x1())
            data = valid_data("x.png")
            target = p / "交付客户/out.html"
            def run(output, *extra):
                (p / "questions.json").write_text(json.dumps(data), "utf8")
                return subprocess.run([sys.executable, str(BUILDER), "--data", "questions.json",
                                       "--output", str(output), *extra], cwd=p, capture_output=True)
            self.assertNotEqual(run(target).returncode, 0)
            self.assertFalse(target.exists())
            self.assertEqual(run("preview.html", "--report", "preview.json").returncode, 0)
            review = json.loads((p/"preview.json").read_text("utf8"))["review"]
            review["reviewer"] = "QA-internal"
            review["items"] = {k: "关键尺寸存在矛盾，确认后才能引用" for k in review["items"]}
            (p/"qa.json").write_text(json.dumps(review), "utf8")
            result = run(target, "--review", "qa.json")
            self.assertEqual(result.returncode, 0, result.stderr)
            html = target.read_text("utf8")
            self.assertIn('content="verified"', html)
            self.assertNotIn("QA-internal", html)
            data["issues"][0]["question"] += " changed"
            self.assertNotEqual(run(target, "--review", "qa.json").returncode, 0)
            self.assertEqual(target.read_text("utf8"), html)

    def test_renewal_group_does_not_link_answers(self):
        data = {"issues":[]}
        for i in range(3):
            q = valid_data("x.png")["issues"][0]
            q.update(id=str(i), answerId=str(i), kind="fact", certificateRenewal=True,
                     originalValues=[["旧有效期", f"2025-01-0{i+1}"]], question=f"证书{i}是否续期？",
                     choices=[dict(value="hold", label="尚未换证", detail="暂不引用")], fields=[])
            data["issues"].append(q)
        builder.renewal_groups(data)
        self.assertEqual(builder.collect_answer_ids(data), ["0","1","2"])
        self.assertTrue(all(q["listGroup"]["id"] == "certificate-renewals" for q in data["issues"]))

    def test_merge_archives_only_matching_unsent_pages_after_validation(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp)
            folder = p / "交付客户"
            folder.mkdir()
            target = folder / "main.html"
            data = {"revision":"B3", "projectId":"P-011", "replaces":["B1","B2"],
                    "issues":[{"answerId":"a"},{"answerId":"b"}]}
            def page(batch, project="P-011"):
                meta = dict(schema="customer-review-input.v1", revision=batch, projectId=project)
                return '<script id="review-data" type="application/json">'+json.dumps(meta)+'</script>'
            target.write_text(page("B1-r2"), "utf8")
            extra = folder/"extra.html"
            extra.write_text(page("B2"), "utf8")
            (folder/"sent.html").write_text(page("B0"), "utf8")
            (folder/"other.html").write_text(page("B2","P-012"), "utf8")
            state = {"cus_batches":{"B1":{"status":"superseded"}, "B2":{"status":"superseded"},
                     "B3":{"status":"exported", "replaces":["B1","B2"], "answer_map":{"a":["c","a"],"b":["c","b"]}}},
                     "items":{"c":{"status":"exported","batch":"B3","members":{"a":{"status":"open"},"b":{"status":"open"}}}}}
            file = p/"governance-state.json"
            file.write_text(json.dumps(state),"utf8")
            with self.assertRaises(ValueError):
                builder._release_customer(target, page("B3"), dict(data,issues=[{"answerId":"a"}]),p/"data.json",file)
            self.assertTrue(extra.exists())
            archived = builder._release_customer(target, page("B3"), data,p/"data.json",file)
            self.assertEqual({Path(x).read_text("utf8") for x in archived},{page("B1-r2"),page("B2")})
            self.assertFalse(extra.exists())
            self.assertEqual(target.read_text("utf8"),page("B3"))
            self.assertTrue((folder/"sent.html").exists())
            self.assertTrue((folder/"other.html").exists())

    def test_strict_checks_reject_internal_prefix_jargon_and_raw_html_excerpts(self):
        base = {
            "issues": [{
                "id": "CUS-1",
                "answerId": "CUS-1.1",
                "kind": "usage",
                "title": "《其他-Basket Mesh产品样册》能否进知识库",
                "question": "《其他-Basket Mesh产品样册》整份文件能否公开使用？",
                "sourceName": "Basket Mesh产品样册.pdf",
                "sourceLocation": "整份文件",
                "evidence": [{"sourceName": "Basket Mesh产品样册.pdf", "location": "第 1 页", "excerpt": "<b>企业简介</b> 内容"}],
                "choices": [{"value": "whole", "label": "可以公开使用"}],
            }]
        }
        with self.assertRaises(ValueError) as ctx:
            builder.customer_checks(base, strict=True)
        msg = str(ctx.exception)
        self.assertIn("内部目录前缀或内部术语", msg)
        self.assertIn("HTML 标签", msg)

    def test_strict_checks_reject_anon_hash_audit_jargon_and_empty_table_pipes(self):
        base = {
            "issues": [{
                "id": "CUS-2",
                "answerId": "CUS-2.1",
                "kind": "usage",
                "title": "《b25832》能否对外公开使用",
                "question": "确认是否为客户项目需求书，禁止直接当成自有规格。",
                "sourceName": "Optical Tester.xlsx",
                "sourceLocation": "整份文件",
                "evidence": [{"sourceName": "Optical Tester.xlsx", "location": "整份文件", "excerpt": "表头 | | | | | 内容"}],
                "choices": [{"value": "whole", "label": "可以公开使用"}],
            }]
        }
        with self.assertRaises(ValueError) as ctx:
            builder.customer_checks(base, strict=True)
        msg = str(ctx.exception)
        self.assertIn("系统哈希编号", msg)
        self.assertIn("空表格分隔符", msg)
