static bool writeHeader(const fs::path& f, bool settings, int n){
 SaveFileHeader h{};
 std::memcpy(h.magic,settings?kSettingsMagic:kSaveMagic,8);
 h.version=settings?kSettingsVersion:kSaveVersion;
 h.payloadSize=sizeof n;h.checksum=SaveChecksum(&n,sizeof n);
 std::ofstream out(f,std::ios::binary);
 out.write((const char*)&h,sizeof h).write((const char*)&n,sizeof n);
 out.close();return out.good();
}
static int readValue(const fs::path& p){
 int value=-1;
 std::ifstream in(p,std::ios::binary);
 in.seekg(sizeof(SaveFileHeader));in.read((char*)&value,sizeof value);
 return in.good()?value:-1;
}
static void saveTest(const char* base){
 using namespace wii_save;
 try{
  auto root=fs::path(base);
  if(!fs::is_directory(root/"SAVE_FIXTURE_ONLY")){check(0,"Requires a disposable test image");return;}
  auto path=root/"save"/"SD_TEMP_PRIVATE";
  bool created=fs::create_directories(path);
  check(created,"Directorio exclusivo de pruebas");
  if(!created)return;
  for(bool settings:{false,true}){
   fs::path p=path/(settings?"system_settings.dat":"slot1.sav"),tmp=p;
   tmp+=".tmp";
   const auto b=backup(p);
   bool ok=true;
   for(int i=1;i<=3;i++){
    ok=ok&&writeHeader(tmp,settings,i)&&publish(tmp,p,settings)&&verified(p,settings)&&readValue(p)==i;
    if(i>1)ok=ok&&verified(b,settings)&&readValue(b)==i-1;
   }
   check(ok,settings?"Ajustes / 3 escrituras":"Partida / 3 escrituras");
   if(!ok)continue;
   check(writeHeader(tmp,!settings,99)&&!publish(tmp,p,settings)&&readValue(p)==3,"Rechazo de cabecera incorrecta");
   std::ofstream(tmp,std::ios::binary)<<"partial";
   check(!publish(tmp,p,settings)&&readValue(p)==3,"Rechazo de temporal incompleto");
   check(fs::remove(p)&&readValue(readable(p,settings))==2&&fs::exists(p),"Recuperacion de copia tras interrupcion");
   bool restored=writeHeader(tmp,settings,4)&&publish(tmp,p,settings);
   std::ofstream(p,std::ios::binary)<<"damaged";
   check(restored&&readable(p,settings)==b&&readValue(b)==2,"Recuperacion tras corrupcion");
   check(eraseSlot(p)&&!fs::exists(b)&&!fs::exists(p),"Borrado de prueba sin resucitar copia");
  }
  check(fs::remove(path),"Retirada del directorio temporal");
 }catch(const std::exception& e){printf("  Error: %.46s\n",e.what());}
}
