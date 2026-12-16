import unittest
from bootstrap import ROOT,CORE,load,Lua51,LuaJIT,between
CATEGORIES=ROOT/'ElvUI_CustomTweaks/Categories'
def game(engine,*files):
 v=load(engine);v.execute('''
  CT={Configs={}};UF={statusbars={},fontstrings={},units={},groupunits={},headers={}};B={};CH={};RU={}
  E.Options={args={maps={args={minimap={args={size={min=24}}}}},unitframe={args={}}}};P.CustomTweaks={};E.db.CustomTweaks={};E.private.CustomTweaks={}
  local original=E.GetModule
  function E:GetModule(name)if name=='CustomTweaks'then return CT elseif name=='UnitFrames'then return UF elseif name=='Bags'then return B elseif name=='Chat'then return CH elseif name=='RaidUtility'then return RU else return original(self,name)end end
  LibStub=function()return{Fetch=function(_,_,value)return value end}end
  function E:UpdateMediaItems()end;function E:UpdateBags()end;function E:UpdateChat()end
  function AB:StyleButton(...)nativeStyleArgs={...}end
  function AB:PositionAndSizeBar()end;function AB:PositionAndSizeBarPet()end;function AB:PositionAndSizeBarShapeShift()end
  function UF:Configure_Power()end;function UF:Configure_Castbar()end;function UF:Configure_Auras(frame,kind)frame[kind].spacing=3 end
  function B:ConstructContainerFrame()end;function CH:Initialize()end;function RU:ToggleRaidUtil()nativeRaidCalls=(nativeRaidCalls or 0)+1 end
  function CH:DisplayChatHistory()historyCalls=(historyCalls or 0)+1 end
  MAX_BOSS_FRAMES=4;NUM_ACTIONBAR_BUTTONS=12;NUM_SHAPESHIFT_SLOTS=10;NUM_PET_ACTION_SLOTS=10;AceGUIWidgetLSMlists={statusbar={},font={}}
 ''')
 for name in files:
  key={'MaxLines':'ChatMaxLines','UnitframeSpacingLimits':'UnitFrameSpacingLimits'}.get(name.split('/')[-1],name.split('/')[-1])
  v.globals().enable_name=key;v.execute('E.private.CustomTweaks[enable_name]=true')
  v.execute((CATEGORIES/(name+'.lua')).read_text('utf-8-sig'))
 v.execute('E.db.CustomTweaks=M.copy(P.CustomTweaks)')
 return v
class TweakCompatibility(unittest.TestCase):
 def test_no_borders_retains_native_alpha_metadata_callbacks_and_no_backdrop(self):
  for engine in [Lua51,LuaJIT]:
   v=game(engine)
   source=(CORE/'ElvUI/Core/General/Toolkit.lua').read_text('utf-8-sig')
   v.execute('''local E=_G.E;local UF,NP={thinBorders=true},{thinBorders=true}
    local backdropr,backdropg,backdropb,backdropa,borderr,borderg,borderb,bordera=.1,.2,.3,.4,.6,.7,.8,1
    local function GetTemplate()end
   '''+between(source,'local function SetTemplate(', '\nlocal function CreateBackdrop(')+'''
    getmetatable(UIParent).__index.SetTemplate=SetTemplate
   ''')
   v.execute('''
    function EnumerateFrames(previous)if not previous then return frames[1]end;for i,frame in ipairs(frames)do if frame==previous then return frames[i+1]end end end
    E.private.CustomTweaks.NoBorders=true;E.frames={};E.unitFrameElements={};E.PixelMode=true
   ''')
   v.execute((CATEGORIES/'misc/NoBorders.lua').read_text('utf-8-sig'))
   v.execute('''
    local f=CreateFrame('Frame');f.customBackdropAlpha=.17
    f:SetTemplate('Transparent',nil,false,true,false,false,true)
    assert(f.template=='Transparent'and f.forcePixelMode and f:GetBackdrop().edgeSize==0 and E.frames[f]and select(4,f:GetBackdropColor())==.17)
    f:SetTemplate('NoBackdrop');assert(f:GetBackdrop()==nil)
    f.callbackBackdropColor=function(self)self:SetBackdropColor(.9,.8,.7,.6)end;f:SetTemplate('Default',nil,true)
    assert(select(4,f:GetBackdropColor())==.6 and f.ignoreUpdates)
   ''')
 def test_power_uses_correct_primitive_and_retains_other_statusbars(self):
  for engine in [Lua51,LuaJIT]:
   v=game(engine,'unitframes/PowerBarTexture');v.execute('''
    local other={};UF.statusbars[other]=true;UF:Configure_Power({})
    local texture={GetObjectType=function()return'Texture'end,SetTexture=function(self,v)self.value=v end}
    UF:Configure_Power({Power=texture});assert(texture.value=='ElvUI Norm'and UF.statusbars[other])
    local bar={GetObjectType=function()return'StatusBar'end,SetStatusBarTexture=function(self,v)self.value=v end};UF.statusbars[bar]=true
    UF:Configure_Power({Power=bar});assert(bar.texture=='ElvUI Norm'and not UF.statusbars[bar])
   ''')
 def test_minimap_and_unitframe_limits_keep_native_paths(self):
  for engine in [Lua51,LuaJIT]:
   v=game(engine,'minimap/MinimapSizeLimits','unitframes/UnitframeSpacingLimits');v.execute('''
    CT.Configs.MinimapSizeLimits();assert(E.Options.args.maps.args.minimap.args.size.min==24)
    for _,name in ipairs({'party','raid','raid40'})do E.Options.args.unitframe.args[name]={args={generalGroup={args={positionsGroup={args={horizontalSpacing={},verticalSpacing={}}}}}}}end
    CT.Configs.UnitFrameSpacingLimits();for _,name in ipairs({'party','raid','raid40'})do assert(E.Options.args.unitframe.args[name].args.generalGroup.args.positionsGroup.args.verticalSpacing.max==200)end
   ''')
 def test_pushed_texture_is_reused_and_clickthrough_handles_all_native_bars(self):
  for engine in [Lua51,LuaJIT]:
   v=game(engine,'actionbars/PushedColor','actionbars/ClickThroughActionBars');v.execute('''
    local b=CreateFrame('Button',nil,UIParent);function b:SetPushedTexture(v)self.pushed=v end
    AB:StyleButton(b,false,true,'sentinel');local pushed=b.pushedmod;AB:StyleButton(b,false,true,'sentinel')
    assert(b.pushedmod==pushed and b.pushed==pushed and nativeStyleArgs[4]=='sentinel')
    AB.handledBars={};for i=1,10 do local name='bar'..i;local bar=CreateFrame('Frame',nil,UIParent);bar.buttons={b};AB.handledBars[name]=bar;E.db.CustomTweaks.ClickThroughActionBars[name]=true;AB:PositionAndSizeBar(name);assert(not bar.mouseEnabled and not b.mouseEnabled)end
    AB:PositionAndSizeBar('missing')
   ''')
 def test_native_bag_buttons_keep_callbacks_and_no_duplicate_stack_button(self):
  for engine in [Lua51,LuaJIT]:
   v=game(engine,'bags/BagButtons');v.execute('''
    local f=CreateFrame('Frame','ElvUI_ContainerFrame',UIParent)
    for _,key in ipairs({'stackButton','sortButton','bagsButton','vendorGraysButton'})do local button=CreateFrame('Button',nil,f);button.normal=button:CreateTexture();function button:GetNormalTexture()return self.normal end;button.click=function()end;button:SetScript('OnClick',button.click);f[key]=button end
    local stack=f.stackButton;E.db.CustomTweaks.BagButtons.stackButton=true;E.db.CustomTweaks.BagButtons.style='TEXTURE'
    B:ConstructContainerFrame('ElvUI_ContainerFrame',false);CT:SetBagButtonStylePosition()
    assert(f.stackButton==stack and stack:GetScript('OnClick')==stack.click and stack:GetWidth()==55 and stack.mortoizeClassicLabel:IsShown())
    E.db.CustomTweaks.BagButtons.style='ICON';CT:SetBagButtonStylePosition();assert(stack:GetWidth()==20 and not stack.mortoizeClassicLabel:IsShown())
   ''')
 def test_chat_moves_legacy_preference_once_and_avoids_repeated_history_clear(self):
  for engine in [Lua51,LuaJIT]:
   v=game(engine,'chat/MaxLines');v.execute('''
    ChatFrame1=CreateFrame('Frame','ChatFrame1',UIParent);CHAT_FRAMES={'ChatFrame1'}
    function ChatFrame1:GetMaxLines()return self.lines or 128 end
    function ChatFrame1:SetMaxLines(v)self.lines=v;self.changes=(self.changes or 0)+1 end
    E.db.chat.chatHistory=true;E.db.CustomTweaks.ChatMaxLines.MaxLines=1500
    E:UpdateChat();E:UpdateChat();assert(ChatFrame1.changes==1 and historyCalls==1 and E.db.chat.maxLines==1500)
    E.db.chat.maxLines=600;E:UpdateChat();assert(ChatFrame1.lines==600 and ChatFrame1.changes==2 and historyCalls==2)
   ''')
 def test_bags_format_keeps_native_event_and_feature_scoped_profile_preference(self):
  for engine in [Lua51,LuaJIT]:
   v=game(engine,'datatexts/BagsTextFormat');v.execute('''
    local native=function()end;DT.RegisteredDataTexts.Bags={eventFunc=native};function DT:LoadDataTexts()loads=(loads or 0)+1 end
    E.db.CustomTweaks.BagsTextFormat.textFormat='FREE';E.global.datatexts.settings.Bags={textFormat='USED'};CT:UpdateDatatext()
    assert(DT.RegisteredDataTexts.Bags.eventFunc==native and E.Mortoize:DataTextSettings('Bags').textFormat=='FREE'and loads==1)
   ''')
 def test_castbar_fonts_text_and_aura_spacing_reapply_after_native_configuration(self):
  for engine in [Lua51,LuaJIT]:
   v=game(engine,'unitframes/CastbarFont','unitframes/CastbarText','unitframes/AuraIconSpacing');v.execute('''
    local f=CreateFrame('Frame','ElvUF_Player',UIParent);f.unit='player';f.Castbar=CreateFrame('StatusBar',nil,f);f.Castbar.Text=f.Castbar:CreateFontString();f.Castbar.Time=f.Castbar:CreateFontString()
    f.Buffs=CreateFrame('Frame',nil,f);f.db={buffs={sizeOverride=18,perrow=4}};UF.fontstrings[f.Castbar.Time]=true
    E.db.CustomTweaks.CastbarFont.Player.text.fontSize=19;E.db.CustomTweaks.CastbarText.Player.text.xOffset=9
    UF:Configure_Castbar(f);assert(select(2,f.Castbar.Text:GetFont())==19 and UF.fontstrings[f.Castbar.Time])
    E:UpdateMediaItems();assert(select(2,f.Castbar.Text:GetFont())==19)
    E.db.CustomTweaks.AuraIconSpacing.spacing=-1;UF:Configure_Auras(f,'Buffs');assert(f.Buffs.spacing==-1 and f.Buffs:GetWidth()==69)
   ''')
 def test_raid_control_missing_controls_and_combat_do_not_throw(self):
  for engine in [Lua51,LuaJIT]:
   v=game(engine,'misc/RaidControl');v.execute('''
    RU:ToggleRaidUtil();RaidUtility_ShowButton=CreateFrame('Frame');RaidUtility_CloseButton=CreateFrame('Frame');RaidUtilityPanel=CreateFrame('Frame')
    combat=true;E.db.CustomTweaks.RaidControl.hide=true;RU:ToggleRaidUtil();assert(CT.raidControlPending)
    combat=false;RU:ToggleRaidUtil();assert(not RaidUtility_ShowButton:IsShown()and not RaidUtilityPanel:IsShown())
    E.db.CustomTweaks.RaidControl.hide=false;RU:ToggleRaidUtil();assert(nativeRaidCalls>=3)
   ''')
if __name__=='__main__':unittest.main()
