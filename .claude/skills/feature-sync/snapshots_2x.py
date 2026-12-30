"""Patches a scratch clone of the app (the current directory) so its GUI snapshots render at 2x, and adds the dark rules view."""
import re
p='crates/postvak-gui/src/test_support.rs';s=open(p).read()
old="""        window
            .window()
            .set_size(slint::LogicalSize::new(1280.0, 800.0));
        window.show().unwrap();"""
assert s.count(old)==1
s=s.replace(old,"""        window.window().dispatch_event(slint::platform::WindowEvent::ScaleFactorChanged { scale_factor: 2.0 });
        // The testing backend takes physical and logical sizes as equal, so the layout size is set again after it
        window.window().set_size(slint::PhysicalSize::new(2560, 1600));
        window.window().dispatch_event(slint::platform::WindowEvent::Resized { size: slint::LogicalSize::new(1280.0, 800.0) });
        window.show().unwrap();""")
open(p,'w').write(s)
p='crates/postvak-gui/src/snapshots.rs';s=open(p).read()
end=s.index('snapshot(&open, "gui_rules_hits_and_proposal")');a=s.rindex('#[test]',0,end);b=s.index('\n}\n',end)+3
d=s[a:b].replace('"light"','"dark"').replace('gui_rules_hits_and_proposal','gui_rules_hits_and_proposal_dark')
d=re.sub(r'fn (\w+)\(',r'fn \1_dark(',d,count=1)
open(p,'w').write(s[:b]+'\n'+d+s[b:])
