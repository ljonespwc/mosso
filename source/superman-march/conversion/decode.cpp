// SPDX-License-Identifier: GPL-3.0-only
// Uses BMC AST/compiler interfaces; see LICENSE-BMC.txt and upstream notices.
#include <fstream>
#include <iostream>
#include <string>
#include <stdexcept>
#include <map>
#include <set>
#include "config.hpp"
#include <boost/spirit/include/qi_parse.hpp>
#include <boost/locale/encoding_utf.hpp>
#include <bmc/braille/text2braille.hpp>
#include <bmc/braille/parsing/grammar/score.hpp>
#include <bmc/braille/semantic_analysis.hpp>
#include <bmc/lilypond.hpp>
using namespace bmc;
// BrailleOrch explicitly specifies downward intervals for every part. Expand
// NIM 5-8 interval doublings before octave/accidental calculation and repeats.
void expand_intervals(braille::ast::score &score){
  for(auto &part:score.parts){
    std::map<std::pair<int,int>,std::map<int,braille::ast::interval>> states;
    for(auto &section:part){int staff=0;for(auto &paragraph:section.paragraphs){
      for(auto &element:paragraph)if(auto m=boost::get<braille::ast::measure>(&element)){
        int voice_id=0;
        for(auto &voice:m->voices)for(auto &pm:voice){int partial=voice_id;
          for(auto &pv:pm){auto &active=states[{staff,partial++}];
            for(auto &sign:pv){
              braille::ast::note *n=boost::get<braille::ast::note>(&sign);
              braille::ast::chord *old=boost::get<braille::ast::chord>(&sign);
              if(!n&&!old)continue;
              braille::ast::chord c;if(old)c=*old;else c.base=*n;
              std::vector<braille::ast::interval> intervals;
              std::set<int> explicit_steps,closing;
              for(size_t i=0;i<c.intervals.size();++i){auto v=c.intervals[i];int step=int(v.steps);
                explicit_steps.insert(step);intervals.push_back(v);
                if(i+1<c.intervals.size()&&c.intervals[i+1].steps==v.steps && !c.intervals[i+1].octave_spec && !c.intervals[i+1].acc){
                  active[step]=v;active[step].acc=boost::none;active[step].octave_spec=boost::none;++i;
                }else if(active.count(step))closing.insert(step);
              }
              for(auto const &v:active)if(!explicit_steps.count(v.first))intervals.push_back(v.second);
              for(auto step:closing)active.erase(step);
              std::sort(intervals.begin(),intervals.end(),[](auto const&a,auto const&b){return a.steps<b.steps;});
              if(!intervals.empty()){c.intervals=intervals;sign=c;}
            }
          }
          voice_id=partial;
        }
      }
      ++staff;
    }}
  }
}
struct JsonNote : boost::static_visitor<void> {
  rational cursor=0;
  bool first=true;
  int staff=1;
  void sep(){if(!first)std::cout<<",";first=false;}
  void base(braille::ast::rhythmic const& n){if(n.as_rational()<=0)throw std::runtime_error("Unresolved nonpositive note duration");std::cout<<"\"start\":\""<<cursor<<"\",\"duration\":\""<<n.as_rational()<<"\",\"type\":\""<<n.get_type()<<"\",\"factor\":\""<<n.get_factor()<<"\",\"dots\":"<<n.get_dots();}
  void pitch(braille::ast::pitched const& n){std::cout<<",\"step\":"<<int(n.step)<<",\"octave\":"<<int(n.octave)-1<<",\"alter\":"<<n.alter<<",\"tie\":"<<(n.tie?"true":"false");}
  void operator()(braille::ast::moving_note const&){throw std::runtime_error("Unsupported moving-note device");}
  void operator()(braille::ast::hand_sign const& n){staff=n.value==braille::ast::hand_sign::right_hand?1:2;}
  void details(braille::ast::note const& n){std::cout<<",\"staff\":"<<staff<<",\"sourceColumn\":"<<n.begin_column<<",\"sourceEndColumn\":"<<n.end_column<<",\"sourceLine\":"<<n.begin_line<<",\"sourceSlurs\":"<<n.slurs.size()<<",\"slurMember\":"<<int(n.slur_member)<<",\"articulations\":[";bool f=true;for(auto a:n.articulations){if(!f)std::cout<<",";f=false;std::cout<<int(a);}std::cout<<"],\"extraStems\":[";f=true;for(auto const& stem:n.extra_stems){if(!f)std::cout<<",";f=false;std::cout<<"{\"type\":\""<<stem.type<<"\",\"dots\":"<<stem.dots<<"}";}std::cout<<"],\"tupletBegin\":[";f=true;for(auto const& t:n.tuplet_begin){if(!f)std::cout<<",";f=false;std::cout<<"\""<<t<<"\"";}std::cout<<"],\"tupletEnd\":"<<n.tuplet_end;}
  void operator()(braille::ast::note const& n){sep();std::cout<<"{";
    if(braille::ast::is_grace(n))std::cout<<"\"start\":\""<<cursor<<"\",\"duration\":\"0/1\",\"grace\":true,\"ambiguousType\":"<<int(n.ambiguous_value);
    else base(n);
    pitch(n);details(n);std::cout<<"}";cursor+=n.as_rational();}
  void operator()(braille::ast::rest const& n){sep();std::cout<<"{";base(n);std::cout<<",\"rest\":true,\"wholeMeasure\":"<<(n.whole_measure?"true":"false")<<",\"sourceColumn\":"<<n.begin_column<<",\"sourceEndColumn\":"<<n.end_column<<",\"sourceLine\":"<<n.begin_line<<"}";cursor+=n.as_rational();}
  void operator()(braille::ast::chord const& n){sep();std::cout<<"{";base(n);pitch(n.base);details(n.base);std::cout<<",\"chord\":true,\"chordIndex\":0,\"allTied\":"<<(n.all_tied?"true":"false")<<"}";int i=0;for(auto const& x:n.intervals){sep();std::cout<<"{";base(n);pitch(x);details(n.base);std::cout<<",\"chord\":true,\"chordIndex\":"<<++i<<",\"allTied\":"<<(n.all_tied?"true":"false")<<"}";}cursor+=n.as_rational();}
  template<typename T> void operator()(T const&){}
};
int main(int argc,char**argv){
  std::locale::global(std::locale(""));
  std::ifstream f(argv[1]);
  std::string input((std::istreambuf_iterator<char>(f)), {});
  auto source=boost::locale::conv::utf_to_utf<wchar_t>(input);
  using It=std::wstring::const_iterator;
  It it=source.begin(), end=source.end();
  bmc::braille::error_handler<It> errors(it,end);
  bmc::braille::score_grammar<It> parser(errors);
  bmc::braille::ast::score score;
  std::cerr<<"parsing\n";bool ok=parse(it,end,parser,score);
  if(!ok || it!=end){ std::wcerr<<L"Parse failed at "<<std::distance(source.cbegin(),it)<<L" / "<<source.size()<<L"\n"<<errors; return 2; }
  expand_intervals(score);
  std::cerr<<"compiling\n";bmc::braille::compiler<decltype(errors)> compiler(errors);
  if(!compiler(score)){std::wcerr<<L"Compile failed\n"<<errors;return 3;}
  std::wcerr<<errors;
  if(!errors.messages->empty())return 4;
  if(argc>2){
    bool first=true; std::cout<<"[";
    for(auto const& part:score.unfolded_part)for(auto const& staff:part)for(auto const& element:staff){
      if(auto m=boost::get<braille::ast::unfolded::measure>(&element)){
        if(!first)std::cout<<","; first=false;
        std::cout<<"{\"count\":"<<m->count<<",\"voices\":[";
        bool fv=true;for(auto const& voice:m->voices)for(auto const& pm:voice)for(auto const& pv:pm){if(!fv)std::cout<<",";fv=false;std::cout<<"[";JsonNote writer;for(auto const& s:pv)boost::apply_visitor(writer,s);std::cout<<"]";}
        std::cout<<"]}";
      }
    }
    std::cout<<"]\n";
  }else{ bmc::lilypond::generator generate(std::cout,true,false,true);generate(score); }
}
