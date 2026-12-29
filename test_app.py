import unittest
from app import Store, WorkflowError

class TestWorkflow(unittest.TestCase):
    def setUp(self): self.store=Store()
    def test_scope_and_review_lock(self):
        self.assertEqual(len(self.store.state("analyst")["reports"]),2)
        self.assertEqual(len(self.store.state("manager")["reports"]),3)
        with self.assertRaises(WorkflowError): self.store.apply("operator","recall_report",{"id":101})
        self.store.apply("analyst","recall_report",{"id":101})
        self.store.apply("analyst","edit_report",{"id":101,"title":"Revised","notes":"Revised sample"})
        self.store.apply("analyst","submit_report",{"id":101})
        self.store.apply("manager","review_report",{"id":101})
        with self.assertRaises(WorkflowError): self.store.apply("analyst","recall_report",{"id":101})
        with self.assertRaises(WorkflowError): self.store.apply("analyst","edit_report",{"id":101,"title":"No","notes":"No"})
        self.assertTrue(any(a["action"]=="Review report" for a in self.store.state("manager")["audit"]))
    def test_tasks(self):
        with self.assertRaises(WorkflowError): self.store.apply("analyst","assign_task",{"title":"Test","assignee":"operator"})
        self.store.apply("manager","assign_task",{"title":"Test","assignee":"operator"})
        new=self.store.state("operator")["tasks"][-1]
        with self.assertRaises(WorkflowError): self.store.apply("analyst","reply_task",{"id":new["id"],"notes":"Wrong author"})
        self.store.apply("operator","reply_task",{"id":new["id"],"notes":"Done"})
        self.store.apply("manager","reopen_task",{"id":new["id"]})
        self.store.apply("operator","reply_task",{"id":new["id"],"notes":"Revised"})
        self.store.apply("manager","close_task",{"id":new["id"]})
        self.assertEqual(self.store.state("operator")["tasks"][-1]["state"],"closed")
    def test_validate(self):
        for data in ({"type":"Unknown","title":"A","notes":"B"},{"type":"Shift","title":"","notes":"B"},{"type":"Shift","title":"A","notes":"B"*1001}):
            with self.assertRaises(WorkflowError): self.store.apply("analyst","create_report",data)
        with self.assertRaises(WorkflowError): self.store.state("intruder")
if __name__=="__main__": unittest.main()
