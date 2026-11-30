#include "objects.h"
#include <iostream>
#include <stdexcept>

int Base::next_id_ = 0;
int Base::live_ = 0;

Base::Base() : id_(++next_id_) {
    ++live_;
    std::cout << "Base() #" << id_ << '\n';
}

Base::Base(const Base* other) : id_(++next_id_) {
    if (!other) throw std::invalid_argument("null source");
    ++live_;
    std::cout << "Base(pointer) #" << id_ << " from #" << other->id() << '\n';
}

Base::Base(const Base& other) : id_(++next_id_) {
    ++live_;
    std::cout << "Base(copy) #" << id_ << " from #" << other.id() << '\n';
}

Base::~Base() {
    std::cout << "~Base #" << id_ << '\n';
    --live_;
}

void Base::nonvirtual() const { std::cout << "Base::nonvirtual\n"; }
void Base::virtual_method() const { std::cout << "Base::virtual_method\n"; }
void Base::call_nonvirtual() const {
    std::cout << "Base::call_nonvirtual -> ";
    nonvirtual();
}
void Base::call_virtual() const {
    std::cout << "Base::call_virtual -> ";
    virtual_method();
}
std::string Base::classname() const { return "Base"; }
bool Base::isA(const std::string& name) const { return name == "Base"; }

Desc::Desc() : Base() { std::cout << "Desc() #" << id() << '\n'; }
Desc::Desc(const Desc* other) : Base(other) {
    std::cout << "Desc(pointer) #" << id() << '\n';
}
Desc::Desc(const Desc& other) : Base(other) {
    std::cout << "Desc(copy) #" << id() << '\n';
}
Desc::~Desc() { std::cout << "~Desc #" << id() << '\n'; }
void Desc::nonvirtual() const { std::cout << "Desc::nonvirtual\n"; }
void Desc::virtual_method() const { std::cout << "Desc::virtual_method\n"; }
void Desc::derived_only() const { std::cout << "Desc::derived_only #" << id() << '\n'; }
std::string Desc::classname() const { return "Desc"; }
bool Desc::isA(const std::string& name) const {
    return name == "Desc" || Base::isA(name);
}

DeepDesc::DeepDesc() { std::cout << "DeepDesc() #" << id() << '\n'; }
DeepDesc::~DeepDesc() { std::cout << "~DeepDesc #" << id() << '\n'; }
std::string DeepDesc::classname() const { return "DeepDesc"; }
bool DeepDesc::isA(const std::string& name) const {
    return name == "DeepDesc" || Desc::isA(name);
}
